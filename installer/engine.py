#!/usr/bin/env python3
"""Complete automated no-UART network installer for TP-Link Archer AX50 v1 'fullimage' packages.

Performs the entire flashing procedure automatically over the network:
  1. Verifies the 'fullimage' container and sub-image CRC32 checksums locally, and hard-blocks
     any 'totalimage' containing U-Boot (IH_TYPE_UBOOT) or GPHY firmware (IH_TYPE_FIRMWARE).
  2. Requires pre-existing, authenticated root SSH access to the router. Stock TP-Link firmware
     with a locked shell is rejected without changing its configuration or starting a listener.
  3. Inspects /proc/mtd and /sys/class/ubi/ubi0_* on the router.
     - Automatically creates kernelB/rootfsB (or kernelA/rootfsA) via 'ubimkvol' if missing.
     - Automatically resizes the target UBI volume via 'ubirsvol' (or 'ubirmvol'+'ubimkvol') if
       the incoming RootFS or Kernel is larger than the current volume allocation (e.g. when
       restoring Stock 27.23 MiB RootFS from OpenWrt).
  4. Streams Kernel and RootFS into the target UBI bank via 'ubiupdatevol' and verifies MD5.
  5. Backs up 'ubootconfigA' (mtd1) and 'ubootconfigB' (mtd2) locally, updates the active bank
     variables, recalculates U-Boot CRC32, writes and verifies both environment partitions, and
     reboots the router into the new firmware.
"""
from __future__ import annotations
import argparse
import tempfile
import hashlib
import os
import re
import shutil
import shlex
import socket
import stat
import struct
import subprocess
import sys
import time
import zlib

UIMAGE_MAGIC = 0x27051956
SQUASHFS_MAGIC = b"hsqs"

IH_TYPE_KERNEL = 2
IH_TYPE_MULTI = 4
IH_TYPE_FIRMWARE = 5
IH_TYPE_FILESYSTEM = 7
IH_TYPE_UBOOT = 11

UBOOT_ENV_SIZE = 0x4000       # 16,384 bytes (5-byte header + 16,379-byte payload)
UBOOT_ENV_DATA_SIZE = UBOOT_ENV_SIZE - 5


def private_backup_dir() -> str:
    base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_STATE_HOME")
    if not base:
        base = os.path.join(os.path.expanduser("~"), ".local", "state")
    path = os.path.join(base, "nexelia-ax50", "backups")
    os.makedirs(path, mode=0o700, exist_ok=True)
    mode = os.lstat(path).st_mode
    if not stat.S_ISDIR(mode) or (os.name != "nt" and mode & 0o077):
        sys.exit("[ERROR] Backup directory is not private")
    return path


def save_private_backup(folder: str, name: str, data: bytes) -> str:
    path = os.path.join(folder, name)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)
    return path


def parse_uimage_header(data: bytes, off: int = 0) -> dict | None:
    if off + 64 > len(data):
        return None
    hdr = bytearray(data[off : off + 64])
    magic, hcrc, ts, size, load, ep, dcrc, os_t, arch, itype, comp, name = (
        struct.unpack(">7I4B32s", hdr)
    )
    if magic != UIMAGE_MAGIC or off + 64 + size > len(data):
        return None
    hdr[4:8] = b"\x00\x00\x00\x00"
    if (zlib.crc32(hdr) & 0xFFFFFFFF) != hcrc:
        return None
    payload = data[off + 64 : off + 64 + size]
    if (zlib.crc32(payload) & 0xFFFFFFFF) != dcrc:
        return None
    return {
        "offset": off,
        "hcrc": hcrc,
        "timestamp": ts,
        "size": size,
        "load": load,
        "ep": ep,
        "dcrc": dcrc,
        "os": os_t,
        "arch": arch,
        "type": itype,
        "comp": comp,
        "name": name.split(b"\x00", 1)[0].decode("latin1", "replace"),
    }


def unpack_and_verify_fullimage_bytes(data: bytes, source: str = "<memory>") -> tuple[bytes, bytes, str, str]:
    """Parse a multi-uImage 'fullimage', reject U-Boot/GPHY sections, and return:
    (rootfs_squashfs_bytes, kernel_uimage_bytes, fw_type, kernel_name)."""
    if not isinstance(data, bytes):
        raise TypeError("Firmware snapshot must be immutable bytes")

    outer = parse_uimage_header(data, 0)
    if not outer or outer["type"] != IH_TYPE_MULTI:
        sys.exit(
            f"[ERROR] File {source} is not a valid IH_TYPE_MULTI uImage container "
            "(or has a corrupted CRC32 checksum)."
        )

    print(
        f"[1/5] Verified outer container: '{outer['name']}' "
        f"({len(data):,} B, CRC32=0x{outer['dcrc']:08x})"
    )

    cur = 72  # 64-byte outer uImage header + 8-byte multi-image size table
    end = 64 + outer["size"]
    rootfs_blob = None
    kernel_blob = None
    kernel_name = ""

    while cur < end:
        sub = parse_uimage_header(data, cur)
        if not sub:
            sys.exit(f"[ERROR] Corrupted sub-image header or CRC32 at offset 0x{cur:x}")

        sname = sub["name"]
        stype = sub["type"]
        ssize = sub["size"]
        print(
            f"      -> Sub-image: '{sname}' (type={stype}, size={ssize:,} B, "
            f"CRC32=0x{sub['dcrc']:08x})"
        )

        # CRITICAL SAFETY GUARD: Never allow U-Boot or GPHY firmware in fullimage
        if stype in (IH_TYPE_UBOOT, IH_TYPE_FIRMWARE) or "u-boot" in sname.lower() or "gphy" in sname.lower():
            sys.exit(
                f"\n[SAFETY BLOCK] Detected forbidden section '{sname}' (type={stype})!\n"
                "This file is a 'totalimage' (contains U-Boot bootloader or GPHY firmware).\n"
                "The installer only accepts safe 'fullimage' packages (RootFS + Kernel only)\n"
                "to ensure mtd0 (uboot) and mtd3 (gphyfirmware) are never overwritten."
            )

        if stype == IH_TYPE_FILESYSTEM:
            # Strip 64-byte uImage header for RootFS (exact behavior of U-Boot upgrade_img)
            rootfs_blob = data[cur + 64 : cur + 64 + ssize]
            if rootfs_blob[:4] != SQUASHFS_MAGIC:
                sys.exit("[ERROR] RootFS section does not start with SquashFS magic ('hsqs')!")
        elif stype == IH_TYPE_KERNEL:
            # Keep 64-byte uImage header for Kernel (exact behavior of U-Boot upgrade_img)
            kernel_blob = data[cur : cur + 64 + ssize]
            kernel_name = sname
        else:
            sys.exit(f"[ERROR] Unknown sub-image type: type={stype} ({sname})")

        part_len = 64 + ssize
        pad = (16 - (part_len % 16)) % 16
        cur += part_len + pad

    if not rootfs_blob or not kernel_blob:
        sys.exit("[ERROR] Fullimage is missing RootFS or Kernel section!")

    if "3.10" in kernel_name or "LTQCPE Linux" in kernel_name:
        fw_type = "stock"
    else:
        fw_type = "openwrt"

    return rootfs_blob, kernel_blob, fw_type, kernel_name


def unpack_and_verify_fullimage(path: str) -> tuple[bytes, bytes, str, str]:
    if not os.path.isfile(path):
        sys.exit(f"[ERROR] File not found: {path}")
    with open(path, "rb") as source:
        data = source.read()
    return unpack_and_verify_fullimage_bytes(data, path)


# ---------------------------------------------------------------------------
# U-Boot Environment Parsing & Building
# ---------------------------------------------------------------------------

def parse_uboot_env(raw: bytes) -> tuple[bool, int, dict[str, str]]:
    """Verify CRC32 of a 16 KiB redundant U-Boot env block and parse key=value pairs."""
    if len(raw) < UBOOT_ENV_SIZE:
        return False, 0, {}
    stored_crc = struct.unpack(">I", raw[:4])[0]
    flags = raw[4]
    body = raw[5:UBOOT_ENV_SIZE]
    calc_crc = zlib.crc32(body) & 0xFFFFFFFF
    if stored_crc != calc_crc:
        return False, flags, {}

    env: dict[str, str] = {}
    for entry in body.split(b"\x00"):
        if not entry:
            break
        if b"=" in entry:
            k, v = entry.split(b"=", 1)
            env[k.decode("latin1")] = v.decode("latin1")
    return True, flags, env


def build_uboot_env(env: dict[str, str], flags: int, part_size: int = 0x40000) -> bytes:
    """Serialize key=value pairs into a U-Boot redundant environment block with CRC32."""
    items = [f"{k}={v}".encode("latin1") for k, v in env.items()]
    payload = b"\x00".join(items) + b"\x00\x00"
    if len(payload) > UBOOT_ENV_DATA_SIZE:
        raise ValueError(f"U-Boot environment exceeds {UBOOT_ENV_DATA_SIZE} bytes!")
    body = payload.ljust(UBOOT_ENV_DATA_SIZE, b"\x00")
    crc = zlib.crc32(body) & 0xFFFFFFFF
    block_16k = struct.pack(">IB", crc, flags & 0xFF) + body
    if part_size > len(block_16k):
        return block_16k + (b"\xff" * (part_size - len(block_16k)))
    return block_16k


# ---------------------------------------------------------------------------
# SSH Transport
# ---------------------------------------------------------------------------

class RouterSSH:
    def __init__(self, ip: str, user: str = "root", port: int = 22, identity_file: str | None = None):
        self.ip = ip
        self.user = user
        self.port = port
        self.identity_file = identity_file
        self._control_dir = tempfile.TemporaryDirectory(prefix="ax50-ssh-")
        self.ctrl_path = os.path.join(self._control_dir.name, "control")

    @property
    def base_opts(self) -> list[str]:
        opts = [
            "-o", "StrictHostKeyChecking=yes",
            "-o", "ConnectTimeout=8",
            "-o", "LogLevel=ERROR",
            "-o", "HostKeyAlgorithms=+ssh-rsa",
            "-o", "PubkeyAcceptedKeyTypes=+ssh-rsa",
            "-o", f"ControlPath={self.ctrl_path}",
            "-p", str(self.port),
        ]
        if self.identity_file:
            opts.extend(["-i", self.identity_file])
        return opts

    def is_port_open(self, timeout: float = 3.0) -> bool:
        try:
            with socket.create_connection((self.ip, self.port), timeout=timeout):
                return True
        except OSError:
            return False

    def try_open_master(self, batch_mode: bool = False) -> bool:
        extra = ["-o", "BatchMode=yes"] if batch_mode else []
        cmd = [
            "ssh",
            *self.base_opts,
            *extra,
            "-o", "ControlMaster=yes",
            "-o", "ControlPersist=180",
            "-fN",
            f"{self.user}@{self.ip}",
        ]
        res = subprocess.run(
            cmd,
            stderr=subprocess.DEVNULL if batch_mode else None,
        )
        if res.returncode != 0:
            return False
        # Verify that the authenticated SSH account can execute shell commands.
        test = subprocess.run(
            ["ssh", *self.base_opts, f"{self.user}@{self.ip}", "echo AX50_OK"],
            capture_output=True,
        )
        if b"AX50_OK" not in test.stdout:
            self.close_master()
            return False
        return True

    def close_master(self) -> None:
        subprocess.run(
            ["ssh", *self.base_opts, "-O", "exit", f"{self.user}@{self.ip}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def run(self, remote_cmd: str, input_bytes: bytes | None = None, check: bool = True) -> subprocess.CompletedProcess:
        wrapped_cmd = f"PATH=/usr/sbin:/usr/bin:/sbin:/bin:$PATH; {remote_cmd}"
        cmd = ["ssh", *self.base_opts, f"{self.user}@{self.ip}", wrapped_cmd]
        res = subprocess.run(cmd, input=input_bytes, capture_output=True)
        if check and res.returncode != 0:
            err = res.stderr.decode("utf-8", "replace").strip()
            out = res.stdout.decode("utf-8", "replace").strip()
            sys.exit(
                f"[ERROR] Remote command failed (exit code {res.returncode}):\n"
                f"  CMD: {remote_cmd}\n  OUT: {out}\n  ERR: {err}"
            )
        return res


def detect_running_slot(cmdline: str) -> str | None:
    for pattern in (
        r"\bactive_bank=([AB])\b",
        r"\bubi\.block=0,rootfs([AB])\b",
        r"\brootfs([AB])\b",
    ):
        m = re.search(pattern, cmdline)
        if m:
            return m.group(1)
    return None


PORTABLE_TRANSPORT = False


def main(
    argv: list[str] | None = None,
    *,
    firmware_data: bytes | None = None,
    expected_sha256: str | None = None,
) -> int:
    parser = argparse.ArgumentParser(
        description="Automated network installer for safe fullimage packages (no U-Boot) on TP-Link Archer AX50 v1"
    )
    parser.add_argument("ip", nargs="?", help="Router IP address (e.g. 192.168.0.1 or 192.168.1.1)")
    parser.add_argument("firmware", nargs="?", help="Path to fullimage file (e.g. out/openwrt-ax50-fullimage.img)")
    parser.add_argument("--slot", choices=["A", "B", "auto"], default="auto", help="Target UBI bank (A, B, or auto)")
    parser.add_argument("--user", default="root", help="SSH username (default: root)")
    parser.add_argument("--identity", help="Existing SSH private key for a router that already allows shell access")
    parser.add_argument("--port", type=int, default=22, help="SSH port (default: 22)")
    parser.add_argument("--no-reboot", action="store_true", help="Do not reboot the router after flashing")
    parser.add_argument("--dry-run", action="store_true", help="Only verify the image and router state without writing")
    args = parser.parse_args(argv)

    missing = [] if PORTABLE_TRANSPORT else [tool for tool in ("ssh",) if shutil.which(tool) is None]
    if missing:
        sys.exit("[ERROR] Missing host tools: " + ", ".join(missing))

    print("=== TP-Link Archer AX50 v1 — Automated Firmware Installer (Fullimage, NO U-Boot) ===\n")

    router_ip = args.ip
    if not router_ip:
        try:
            router_ip = input("Enter router IP address [192.168.1.1]: ").strip() or "192.168.1.1"
        except EOFError:
            sys.exit("[ERROR] No router IP address provided.")

    fw_path = args.firmware
    if not fw_path:
        default_fw = "out/openwrt-ax50-fullimage.img"
        try:
            fw_path = input(f"Enter path to fullimage file [{default_fw}]: ").strip() or default_fw
        except EOFError:
            sys.exit("[ERROR] No firmware file path provided.")

    # 1. Verify fullimage locally (catalog SHA-256 in GUI mode, CRC32 + no U-Boot/GPHY)
    if firmware_data is None:
        if expected_sha256 is not None:
            sys.exit("[ERROR] Expected SHA-256 requires an in-memory firmware snapshot.")
        rootfs_blob, kernel_blob, fw_type, kernel_name = unpack_and_verify_fullimage(fw_path)
    else:
        if expected_sha256 is None:
            sys.exit("[ERROR] In-memory firmware requires an expected SHA-256.")
        rootfs_blob, kernel_blob, fw_type, kernel_name = unpack_and_verify_fullimage_bytes(
            firmware_data, fw_path
        )
        if hashlib.sha256(firmware_data).hexdigest() != expected_sha256:
            sys.exit("[ERROR] In-memory firmware does not match the verified catalog SHA-256.")

    target_slot = args.slot
    target_desc = (
        "auto (inactive bank opposite to running slot)"
        if target_slot == "auto"
        else f"Slot {target_slot} (kernel{target_slot} + rootfs{target_slot})"
    )

    print(
        f"      Detected firmware type : {fw_type.upper()} ({kernel_name})\n"
        f"      Target UBI bank        : {target_desc}\n"
        f"      Kernel size            : {len(kernel_blob):,} B\n"
        f"      RootFS size            : {len(rootfs_blob):,} B\n"
    )

    # 2. Require an existing authenticated SSH session. Never modify stock configuration to gain access.
    print(f"[2/5] Checking SSH access ({args.user}@{router_ip}:{args.port})...")
    if args.identity and (not os.path.isfile(args.identity) or os.path.islink(args.identity)):
        sys.exit("[ERROR] SSH identity must be a regular file")
    ssh = RouterSSH(router_ip, user=args.user, port=args.port, identity_file=args.identity)
    connected = False
    ssh_port_open = ssh.is_port_open(timeout=3.0)
    if ssh_port_open:
        print(f"      TCP port {args.port} is open — trying authenticated SSH...")
        connected = ssh.try_open_master(batch_mode=True)

    if not connected and ssh_port_open:
        print(f"      Trying interactive SSH login on port {args.port}...")
        connected = ssh.try_open_master(batch_mode=False)

    if not connected:
        sys.exit(
            "[ERROR] Authenticated SSH access is required before installation. "
            "Unmodified stock TP-Link firmware is unsupported; no configuration was changed."
        )

    try:
        info_script = (
            "cat /proc/cmdline; echo '---MTD---'; cat /proc/mtd; echo '---UBI---'; "
            "for v in /sys/class/ubi/ubi0_*; do "
            "[ -e \"$v/name\" ] && echo \"$(basename $v):$(cat $v/name):$(cat $v/usable_eb_size):$(cat $v/reserved_ebs)\"; "
            "done; echo '---MOUNT---'; cat /proc/mounts"
        )
        res = ssh.run(info_script)
        out_text = res.stdout.decode("utf-8", "replace")
        cmdline_part, rest = out_text.split("---MTD---", 1)
        mtd_part, rest = rest.split("---UBI---", 1)
        ubi_part, mount_part = rest.split("---MOUNT---", 1)

        running_slot = detect_running_slot(cmdline_part)
        if target_slot == "auto":
            if running_slot in ("A", "B"):
                target_slot = "B" if running_slot == "A" else "A"
                print(f"      Running bank detected  : Slot {running_slot} -> flashing inactive Slot {target_slot} (kernel{target_slot} + rootfs{target_slot})")
            else:
                sys.exit("[ERROR] Cannot determine running bank from /proc/cmdline. Refusing to guess target slot.")
        elif running_slot == target_slot:
            sys.exit(f"[ERROR] Slot {target_slot} is currently running. Refusing in-place overwrite.")

        mtd_map: dict[str, str] = {}
        for line in mtd_part.splitlines():
            if line.startswith("mtd") and ":" in line and '"' in line:
                dev = line.split(":", 1)[0].strip()
                label = line.split('"')[1]
                mtd_map[label] = dev

        for req_mtd in ("ubootconfigA", "ubootconfigB", "system_sw"):
            if req_mtd not in mtd_map:
                sys.exit(f"[ERROR] MTD partition '{req_mtd}' not found in /proc/mtd:\n{mtd_part}")

        # A failed environment write after updating UBI leaves the new bank
        # stranded. Check both MTD partitions before creating or resizing a
        # volume, and before writing either kernel or rootfs.
        for label in ("ubootconfigA", "ubootconfigB"):
            flags_path = f"/sys/class/mtd/{mtd_map[label]}/flags"
            flags_text = ssh.run(f"cat {shlex.quote(flags_path)}").stdout.decode("ascii", "replace").strip()
            try:
                flags = int(flags_text, 0)
            except ValueError:
                sys.exit(f"[ERROR] Cannot parse MTD flags for {label}: {flags_text!r}")
            if not (flags & 0x400):
                if args.dry_run:
                    print(f"      [DRY-RUN] {label} is read-only (flags={flags_text}); live flash would be refused.")
                else:
                    sys.exit(f"[ERROR] {label} is read-only (flags={flags_text}). No UBI data was changed.")

        def parse_ubi_list(text: str) -> dict[str, tuple[str, int]]:
            vols: dict[str, tuple[str, int]] = {}
            for line in text.strip().splitlines():
                parts = line.strip().split(":")
                if len(parts) == 4:
                    vdev, vname, eb_sz, ebs = parts[0], parts[1], int(parts[2]), int(parts[3])
                    vols[vname] = (f"/dev/{vdev}", eb_sz * ebs)
            return vols

        ubi_vols = parse_ubi_list(ubi_part)
        k_vol_name = f"kernel{target_slot}"
        r_vol_name = f"rootfs{target_slot}"

        # Auto-create missing UBI volumes (e.g. kernelB/rootfsB on factory Stock router)
        for vname, min_sz in ((k_vol_name, max(len(kernel_blob), 3555328)), (r_vol_name, len(rootfs_blob))):
            if vname not in ubi_vols:
                if args.dry_run:
                    print(f"      [DRY-RUN] UBI volume '{vname}' does not exist — would create ({min_sz:,} B).")
                    ubi_vols[vname] = ("/dev/ubi0_new", min_sz)
                else:
                    print(f"      Creating missing UBI volume '{vname}' ({min_sz:,} B)...")
                    ssh.run(f"ubimkvol /dev/ubi0 -N {shlex.quote(vname)} -s {min_sz}")

        if not args.dry_run:
            ubi_refresh = ssh.run(
                "for v in /sys/class/ubi/ubi0_*; do "
                "[ -e \"$v/name\" ] && echo \"$(basename $v):$(cat $v/name):$(cat $v/usable_eb_size):$(cat $v/reserved_ebs)\"; "
                "done"
            ).stdout.decode("utf-8", "replace")
            ubi_vols = parse_ubi_list(ubi_refresh)

        k_dev, k_cap = ubi_vols[k_vol_name]
        r_dev, r_cap = ubi_vols[r_vol_name]

        r_idx = r_dev.split("_")[-1]
        in_place_active = f"ubiblock0_{r_idx}" in mount_part or f"ubi0:{r_vol_name}" in mount_part
        if in_place_active:
            sys.exit(f"[ERROR] Slot {target_slot} is mounted as rootfs. Refusing in-place overwrite.")

        # Auto-resize UBI volumes if incoming image exceeds current allocation (e.g. Stock RootFS 215 LEBs vs 212 LEBs)
        for vname, vdev, vcap, req_sz in (
            (k_vol_name, k_dev, k_cap, len(kernel_blob)),
            (r_vol_name, r_dev, r_cap, len(rootfs_blob)),
        ):
            if req_sz > vcap:
                if args.dry_run:
                    print(
                        f"      [DRY-RUN] Volume {vname} ({vcap:,} B) is smaller than image ({req_sz:,} B) "
                        "— would automatically resize (ubirsvol / ubirmvol+ubimkvol)."
                    )
                else:
                    if vname == r_vol_name and in_place_active:
                        sys.exit(
                            f"[ERROR] Volume {vname} requires resizing ({vcap:,} B -> {req_sz:,} B), "
                            "but is currently mounted! Flash to the alternate UBI bank instead."
                        )
                    print(f"      Resizing UBI volume {vname} ({vcap:,} B -> {req_sz:,} B)...")
                    vol_id = vdev.split("_")[-1]
                    resize_cmd = (
                        f"ubirsvol /dev/ubi0 -N {shlex.quote(vname)} -s {req_sz} 2>/dev/null || "
                        f"(ubirmvol /dev/ubi0 -N {shlex.quote(vname)} && "
                        f"ubimkvol /dev/ubi0 -n {shlex.quote(vol_id)} -N {shlex.quote(vname)} -s {req_sz})"
                    )
                    ssh.run(resize_cmd)

        if not args.dry_run:
            ubi_refresh = ssh.run(
                "for v in /sys/class/ubi/ubi0_*; do "
                "[ -e \"$v/name\" ] && echo \"$(basename $v):$(cat $v/name):$(cat $v/usable_eb_size):$(cat $v/reserved_ebs)\"; "
                "done"
            ).stdout.decode("utf-8", "replace")
            ubi_vols = parse_ubi_list(ubi_refresh)
            k_dev, k_cap = ubi_vols[k_vol_name]
            r_dev, r_cap = ubi_vols[r_vol_name]
            r_idx = r_dev.split("_")[-1]
            if len(kernel_blob) > k_cap or len(rootfs_blob) > r_cap:
                sys.exit("[ERROR] UBI resize did not provide enough space for the images.")

        print(f"      MTD partitions         : ubootconfigA=/dev/{mtd_map['ubootconfigA']}, ubootconfigB=/dev/{mtd_map['ubootconfigB']}")
        print(f"      Volume {k_vol_name:7s}         : {k_dev} (capacity {k_cap:,} B)")
        print(f"      Volume {r_vol_name:7s}         : {r_dev} (capacity {r_cap:,} B)")

        # 3. Read & back up U-Boot environment from ubootconfigA and ubootconfigB
        print("\n[3/5] Reading and backing up U-Boot environment (ubootconfigA / ubootconfigB)...")
        raw_a = ssh.run(f"dd if=/dev/{mtd_map['ubootconfigA']} bs=65536 count=4 2>/dev/null").stdout
        raw_b = ssh.run(f"dd if=/dev/{mtd_map['ubootconfigB']} bs=65536 count=4 2>/dev/null").stdout

        backups = private_backup_dir()
        ts_str = time.strftime("%Y%m%d_%H%M%S") + f"_{os.getpid()}"
        bak_a = save_private_backup(backups, f"ubootconfigA_{ts_str}.bin", raw_a)
        bak_b = save_private_backup(backups, f"ubootconfigB_{ts_str}.bin", raw_b)
        print(f"      Saved local backup: {bak_a}, {bak_b}")

        ok_a, flags_a, env_a = parse_uboot_env(raw_a)
        ok_b, flags_b, env_b = parse_uboot_env(raw_b)
        if ok_a:
            env = env_a
            cur_flags = flags_a
            print(f"      ubootconfigA CRC32 OK (flags=0x{flags_a:02x}, vars={len(env)})")
        elif ok_b:
            env = env_b
            cur_flags = flags_b
            print(f"      ubootconfigB CRC32 OK (flags=0x{flags_b:02x}, vars={len(env)})")
        else:
            sys.exit("[ERROR] Neither ubootconfigA nor ubootconfigB has a valid CRC32 (0x4000)!")

        if "ethaddr" not in env:
            sys.exit("[ERROR] U-Boot environment is missing MAC address (ethaddr)! Aborting for safety.")

        # Prepare updated U-Boot environment variables
        new_env = dict(env)
        if fw_type == "stock":
            new_env["update_chk"] = "0" if target_slot == "A" else "2"
            new_env["active_bank"] = target_slot
            new_env["kernel_vol"] = f"kernel{target_slot}"
            new_env["rootfs_vol"] = f"rootfs{target_slot}"
            new_env["rootfsname"] = f"rootfs{target_slot}"
            new_env["bootcmd"] = "run flash_flash"
        else:
            ubiblock_idx = r_idx if r_idx.isdigit() else ("1" if target_slot == "A" else "4")
            upd_chk = "0" if target_slot == "A" else "2"
            slot_lower = target_slot.lower()
            new_env[f"slot{slot_lower}_args"] = (
                f"setenv bootargs console=ttyLTQ0,115200 cca=5 ethaddr=$(ethaddr) "
                f"ubi.mtd=system_sw,2048 ubi.block=0,rootfs{target_slot} "
                f"root=/dev/ubiblock0_{ubiblock_idx} rootfstype=squashfs ro "
                f"init=/etc/preinit active_bank={target_slot} update_chk={upd_chk} "
                f"maxcpus=4 print-fatal-signals=1 panic=10 oops=panic "
                f"softlockup_panic=1 hung_task_panic=1"
            )
            new_env[f"boot_slot{slot_lower}"] = (
                f"run ubi_init; ubi read 0x80800000 kernel{target_slot}; "
                f"run slot{slot_lower}_args; bootm 0x80800000; reset"
            )
            new_env["update_chk"] = upd_chk
            new_env["active_bank"] = target_slot
            new_env["bootcmd"] = f"run boot_slot{slot_lower}"

        new_env_a = build_uboot_env(new_env, (cur_flags + 2) & 0xFF, len(raw_a))
        new_env_b = build_uboot_env(new_env, (cur_flags + 1) & 0xFF, len(raw_b))

        if args.dry_run:
            print(
                f"      [DRY-RUN] New U-Boot vars: active_bank={new_env['active_bank']}, "
                f"update_chk={new_env['update_chk']}, bootcmd='{new_env['bootcmd']}'"
            )
            print("\n[DRY-RUN] Verification completed successfully. No data was written to flash.")
            return 0

        # 4. Write Kernel and RootFS to UBI volumes
        print(f"\n[4/5] Writing firmware to Bank {target_slot} ({k_vol_name} + {r_vol_name})...")
        print(f"      Flashing {k_vol_name} ({len(kernel_blob):,} B -> {k_dev})...")
        ssh.run(f"ubiupdatevol {shlex.quote(k_dev)} -s {len(kernel_blob)} -", input_bytes=kernel_blob)

        if not in_place_active:
            print(f"      Flashing {r_vol_name} ({len(rootfs_blob):,} B -> {r_dev})...")
            ssh.run(f"ubiupdatevol {shlex.quote(r_dev)} -s {len(rootfs_blob)} -", input_bytes=rootfs_blob)

            # Verify UBI update state (upd_marker=0, corrupted=0) and read-back MD5 checksum
            k_sys = f"/sys/class/ubi/{os.path.basename(k_dev)}"
            r_sys = f"/sys/class/ubi/{os.path.basename(r_dev)}"
            verify_cmd = (
                f"cat {k_sys}/upd_marker {k_sys}/corrupted {r_sys}/upd_marker {r_sys}/corrupted; "
                f"head -c {len(kernel_blob)} {shlex.quote(k_dev)} | md5sum | awk '{{print $1}}'; "
                f"head -c {len(rootfs_blob)} {shlex.quote(r_dev)} | md5sum | awk '{{print $1}}'"
            )
            v_lines = ssh.run(verify_cmd).stdout.decode("utf-8", "replace").strip().splitlines()
            exp_k_md5 = hashlib.md5(kernel_blob).hexdigest()
            exp_r_md5 = hashlib.md5(rootfs_blob).hexdigest()
            if len(v_lines) < 6 or v_lines[:4] != ["0", "0", "0", "0"] or v_lines[4] != exp_k_md5 or v_lines[5] != exp_r_md5:
                sys.exit(
                    f"[ERROR] MD5 verification after UBI volume update failed!\n"
                    f"  Expected: kernel={exp_k_md5}, rootfs={exp_r_md5}\n"
                    f"  Read    : {v_lines}"
                )
            print(
                f"      Verified UBI write (MD5 OK): "
                f"{k_vol_name}={len(kernel_blob):,} B ({exp_k_md5[:8]}...), "
                f"{r_vol_name}={len(rootfs_blob):,} B ({exp_r_md5[:8]}...)"
            )

        # 5. Write and verify U-Boot environment (ubootconfigA & ubootconfigB)
        # Write via /tmp file so both Stock mtd v1 and OpenWrt mtd v2 work reliably
        print(f"\n[5/5] Updating U-Boot environment (active_bank={target_slot}, bootcmd='{new_env['bootcmd']}')...")
        ssh.run("cat > /tmp/ubootconfigB.bin && mtd write /tmp/ubootconfigB.bin ubootconfigB && rm -f /tmp/ubootconfigB.bin", input_bytes=new_env_b)
        ssh.run("cat > /tmp/ubootconfigA.bin && mtd write /tmp/ubootconfigA.bin ubootconfigA && rm -f /tmp/ubootconfigA.bin", input_bytes=new_env_a)

        verify_a = ssh.run(f"dd if=/dev/{mtd_map['ubootconfigA']} bs=16384 count=1 2>/dev/null").stdout
        verify_b = ssh.run(f"dd if=/dev/{mtd_map['ubootconfigB']} bs=16384 count=1 2>/dev/null").stdout
        if verify_a != new_env_a[:UBOOT_ENV_SIZE] or verify_b != new_env_b[:UBOOT_ENV_SIZE]:
            sys.exit("[ERROR] Read-back verification of U-Boot environment failed!")
        print("      Verified read-back of ubootconfigA and ubootconfigB.")

        if in_place_active:
            print(
                f"\n      Note: {r_vol_name} ({r_dev}) is the currently mounted rootfs.\n"
                "      Staging rootfs image to /tmp/new_rootfs.squashfs and performing ramfs update..."
            )
            ssh.run("cat > /tmp/new_rootfs.squashfs", input_bytes=rootfs_blob)
            upgrade_cmd = (
                "sync; "
                "cp /bin/busybox /usr/sbin/ubiupdatevol /tmp/; "
                f"(sleep 1; umount -l /rom 2>/dev/null; "
                f"ubiupdatevol {shlex.quote(r_dev)} /tmp/new_rootfs.squashfs && reboot -f) "
                ">/dev/console 2>&1 &"
            )
            ssh.run(upgrade_cmd)
            print("\n[SUCCESS] Triggered in-place active slot update and router reboot!")
            return 0

        if not args.no_reboot:
            print("\n[SUCCESS] Firmware and U-Boot environment written and verified. Rebooting router...")
            ssh.run("sync; (sleep 1; reboot) >/dev/null 2>&1 &", check=False)
        else:
            print("\n[SUCCESS] Firmware and U-Boot environment written and verified (--no-reboot).")

    finally:
        ssh.close_master()

    return 0


if __name__ == "__main__":
    sys.exit(main())
