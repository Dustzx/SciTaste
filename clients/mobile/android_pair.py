"""Temporary TLS identity for the native app. No shared certificates in the APK."""

import hashlib
import ipaddress
import ssl
import subprocess
import tempfile
from pathlib import Path


def enable_tls(server, address):
    address = ipaddress.IPv4Address(address)
    if address.is_unspecified or address.is_multicast:
        raise ValueError("Select one reachable IPv4 address")
    with tempfile.TemporaryDirectory() as directory:
        key, pem = (Path(directory) / name for name in ("key.pem", "cert.pem"))
        subprocess.run(
            [
                "openssl",
                "req",
                "-new",
                "-x509",
                "-nodes",
                "-newkey",
                "rsa:2048",
                "-keyout",
                str(key),
                "-out",
                str(pem),
                "-days",
                "30",
                "-subj",
                "/CN=SciTaste",
                "-addext",
                "subjectAltName=IP:" + str(address),
            ],
            check=True,
            stderr=subprocess.DEVNULL,
        )
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(pem, key)
        pin = hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem.read_text())).hexdigest()
        server.socket = ctx.wrap_socket(
            server.socket, server_side=True, do_handshake_on_connect=False
        )
    return f"ST1|{address}|{server.server_port}|{pin}|{server.auth[7:].decode()}"
