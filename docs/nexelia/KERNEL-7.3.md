# Nexelia AX50: Linux 7.3.7 development snapshot

## PL

Eksperymentalna migracja TP-Link Archer AX50 v1 EU na oficjalne OpenWrt main
e76bf17450cce9ce5cef69841834bf4dbe65840e oraz Linux 7.3.7.
LuCI master 13c437d7501db0f35bd659294271a72b0b2d630f jest przypięte razem
z pozostałymi feedami. Konfiguracja zawiera język polski i panel relayd.
Generowanie defconfig przeszło; metadane celu potwierdzają Linux 7.3.7.

To kod do dalszej pracy, nie wydanie firmware. Nie powstał obraz do wgrania.
Próba przygotowania źródeł zatrzymuje się przed kompilacją, na łatce
434-v6.19-mtd-spinand-esmt-add-support-for-F50L1G41LC.patch. Nie wolno
przedstawiać tego jako sprawdzonego portu ani używać do aktualizacji routera.

## EN

Experimental TP-Link Archer AX50 v1 EU migration onto official OpenWrt main
e76bf17450cce9ce5cef69841834bf4dbe65840e and Linux 7.3.7. Latest checked
LuCI master is pinned at 13c437d7501db0f35bd659294271a72b0b2d630f, with
Polish translations and the relayd UI selected. Package/target defconfig
generation passed and target metadata reports Linux 7.3.7.

Source preparation is blocked on the ESMT backport named above, before any
kernel or driver compilation. No image, boot test or flash test exists.
Keep the deployed Beta 1 firmware as the hardware reference.

## Migration evidence

- FEED-PINS.json: exact feed revisions checked on 2026-12-04.
- mainline-7.3.config: reproducible package/target selection.
- KERNEL-7.3-PATCH-AUDIT.json: 646 independent pristine-kernel dry-runs;
  252 forward-applicable, 95 reverse-applicable, 289 needing investigation.
  Independent tests do not model patch ordering and are not a bug count.
- KERNEL-7.3-RETIRED-BACKPORTS.json: 92 obsolete backports removed from the
  active 7.3 stack, with hashes and reasons. Originals remain under 6.18.
- KERNEL-7.3-PROBE.json: latest sequential preparation result, six jobs max.
- MAINLINE-IMPORT.json / mainline-pending: original AX50 import report;
  three Wi-Fi integration changes still need manual rebasing.

Hardware support derives from the Mateusz AX50 port, Nexelia Beta 1 and
the respective upstream/vendor authors. Existing copyright headers remain.
This is not a clean-room driver implementation or an official OpenWrt port.

The public experimental branch is a complete source snapshot with its own
root, to avoid exporting incomplete shallow history. Native WSL worktrees
retain the original official-upstream commit ancestry for future rebasing.
Do not use the snapshot history as an upstream pull request series.
