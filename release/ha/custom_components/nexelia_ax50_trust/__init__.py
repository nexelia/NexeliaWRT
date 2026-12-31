"""Trust one administrator-pinned AX50 leaf certificate; retain TLS verification.

SPDX-License-Identifier: GPL-2.0-only
This affects HA's shared default client context. A CA certificate is deliberately
not accepted: the router key must not gain authority to issue other identities.
Removal or replacement requires restarting HA to discard the previous context.
"""
import hashlib
import ipaddress
import logging
from datetime import datetime, timezone
from pathlib import Path
import re
import ssl

from cryptography import x509

DOMAIN = "nexelia_ax50_trust"
_LOGGER = logging.getLogger(__name__)


def read_certificate(path, fingerprint, address):
    """Validate the certificate obtained independently through authenticated SSH."""
    if not isinstance(fingerprint, str) or not re.fullmatch(r"[0-9a-f]{64}", fingerprint):
        raise ValueError("A lowercase SHA-256 DER fingerprint is required")
    ip = ipaddress.IPv4Address(address)
    if not (ip in ipaddress.ip_network("10.0.0.0/8") or
            ip in ipaddress.ip_network("172.16.0.0/12") or
            ip in ipaddress.ip_network("192.168.0.0/16")):
        raise ValueError("A LAN IPv4 address is required")
    with Path(path).open("rb") as stream:
        pem = stream.read(16385)
    if len(pem) > 16384 or pem.count(b"-----BEGIN CERTIFICATE-----") != 1 or b"PRIVATE KEY" in pem:
        raise ValueError("Expected exactly one public certificate")
    der = ssl.PEM_cert_to_DER_cert(pem.decode("ascii"))
    if hashlib.sha256(der).hexdigest() != fingerprint:
        raise ValueError("Certificate fingerprint mismatch")
    cert = x509.load_pem_x509_certificate(pem)
    if cert.extensions.get_extension_for_class(x509.BasicConstraints).value.ca:
        raise ValueError("CA certificates are not accepted")
    if ip not in cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value.get_values_for_type(x509.IPAddress):
        raise ValueError("Certificate does not identify this router address")
    now = datetime.now(timezone.utc)
    if not cert.not_valid_before_utc <= now <= cert.not_valid_after_utc:
        raise ValueError("Certificate is not currently valid")
    return pem.decode("ascii")


async def async_setup(hass, config):
    """Extend the verified context with the configured leaf, never CERT_NONE."""
    from homeassistant.util.ssl import get_default_context

    try:
        options = config[DOMAIN]
        relative = Path(options["certificate"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Certificate path must be relative to HA config")
        pem = await hass.async_add_executor_job(
            read_certificate, hass.config.path(str(relative)), options["sha256"], options["address"]
        )
        context = get_default_context()
        if context.verify_mode != ssl.CERT_REQUIRED or not context.check_hostname:
            raise ValueError("HA default TLS verification is not enabled")
        await hass.async_add_executor_job(lambda: context.load_verify_locations(cadata=pem))
    except (KeyError, TypeError, ValueError, OSError, x509.ExtensionNotFound):
        _LOGGER.error("AX50 certificate trust could not be configured; check certificate, address and fingerprint")
        return False
    _LOGGER.info("Loaded the pinned AX50 leaf certificate with TLS hostname verification enabled")
    return True
