"""Install an authenticated LAN HTTPS gateway without exposing the loopback app."""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import secrets
import shutil
import ssl
import subprocess
import sys
from pathlib import Path

import experiment_sync

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private/remote-access"
SERVICE = "scitaste-remote-access.service"


def private_write(path, body):
    if path.is_symlink():
        raise ValueError("Private deployment records cannot be links")
    experiment_sync.atomic_write(path, body.encode())
    os.chmod(path, 0o600)


def prepare(host, port, directory=PRIVATE, upstream_port=8765):
    address = ipaddress.ip_address(host)
    if (
        not address.is_private
        or address.is_unspecified
        or address.is_multicast
        or address.version != 4
    ):
        raise ValueError("Select the actual private IPv4 interface, not all interfaces")
    if type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError("Invalid unprivileged port")
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    if directory.is_symlink():
        raise ValueError("Private deployment directory cannot be linked")
    os.chmod(directory, 0o700)
    config_path = directory / "gateway.json"
    if config_path.exists():
        from remote_gateway import read_config

        current = read_config(config_path)
        if (current["bind_host"], current["bind_port"], current["upstream_port"]) != (
            host,
            port,
            upstream_port,
        ):
            raise ValueError(
                "Existing endpoint differs; preserve it and configure an explicit migration"
            )
        return config_path
    if any(directory.iterdir()):
        raise ValueError(
            "Incomplete deployment exists; inspect before regenerating credentials"
        )
    cert, key = directory / "server.crt", directory / "server.key"
    openssl = shutil.which("openssl")
    if not openssl:
        raise ValueError("OpenSSL executable required for a private TLS certificate")
    subprocess.run(
        [
            openssl,
            "req",
            "-x509",
            "-newkey",
            "rsa:3072",
            "-sha256",
            "-nodes",
            "-days",
            "365",
            "-subj",
            "/CN=SciTaste private workspace",
            "-addext",
            "subjectAltName=IP:" + host,
            "-keyout",
            str(key),
            "-out",
            str(cert),
        ],
        check=True,
        capture_output=True,
        timeout=30,
    )
    os.chmod(key, 0o600)
    os.chmod(cert, 0o600)
    username, password = "scitaste", secrets.token_urlsafe(24)
    der = ssl.PEM_cert_to_DER_cert(cert.read_text())
    fingerprint = hashlib.sha256(der).hexdigest().upper()
    url = f"https://{host}:{port}"
    private_write(
        directory / "ACCESS.txt",
        f"SciTaste 私有访问\n\n地址：{url}\n账号：{username}\n密码：{password}\n\n此安装使用本地自签证书。首次在另一台机器访问时，核对下面SHA256指纹后信任该证书。\n证书SHA256：{fingerprint}\n证书文件：{cert}\n\n此文件包含私有登录信息，不提交Git，不放入报告或技能包。\n",
    )
    private_write(
        config_path,
        json.dumps(
            {
                "schema_version": 1,
                "bind_host": host,
                "bind_port": port,
                "upstream_host": "127.0.0.1",
                "upstream_port": upstream_port,
                "certificate": str(cert),
                "private_key": str(key),
                "credential_sha256": hashlib.sha256(
                    (username + ":" + password).encode()
                ).hexdigest(),
            },
            indent=2,
        )
        + "\n",
    )
    return config_path


def unit_argument(value):
    return (
        '"'
        + str(value).replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%")
        + '"'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["install", "start", "stop", "restart", "status", "logs"]
    )
    parser.add_argument("--host")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    if args.action == "install":
        path = prepare(args.host, args.port)
        folder = (
            Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
            / "systemd/user"
        )
        folder.mkdir(parents=True, exist_ok=True)
        body = (ROOT / "deploy" / SERVICE).read_text()
        interpreter = next(
            (
                path
                for path in [
                    ROOT / ".venv/bin/python",
                    ROOT.parent / ".venv/bin/python",
                ]
                if path.is_file()
            ),
            Path(sys.executable),
        )
        for key, value in {
            "ROOT": ROOT,
            "PYTHON": interpreter,
            "SCRIPT": ROOT / "scripts/remote_gateway.py",
            "CONFIG": path,
        }.items():
            body = body.replace(
                "@" + key + "@",
                str(value).replace("%", "%%")
                if key == "ROOT"
                else unit_argument(value),
            )
        (folder / SERVICE).write_text(body)
        subprocess.run(
            ["systemd-analyze", "--user", "verify", str(folder / SERVICE)],
            check=True,
            capture_output=True,
        )
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
        subprocess.run(["systemctl", "--user", "enable", "--now", SERVICE], check=True)
        print(
            "HTTPS gateway enabled. Private access instructions: "
            + str(PRIVATE / "ACCESS.txt")
        )
    elif args.action == "logs":
        subprocess.run(
            ["journalctl", "--user", "-u", SERVICE, "-n", "30", "--no-pager"],
            check=True,
        )
    else:
        subprocess.run(["systemctl", "--user", args.action, SERVICE], check=True)


if __name__ == "__main__":
    main()
