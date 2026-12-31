"""Exercise the desktop tunnel using a temporary loopback-only SSH test endpoint."""

from pathlib import Path
import json
import os
import socket
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
import paramiko


class Station(paramiko.ServerInterface):
    def __init__(self, identity):
        self.identity = identity

    def get_allowed_auths(self, username):
        return "publickey"

    def check_auth_publickey(self, username, key):
        if username == "fixture" and key == self.identity:
            return paramiko.AUTH_SUCCESSFUL
        return paramiko.AUTH_FAILED

    def check_channel_direct_tcpip_request(self, channel_id, origin, destination):
        if destination == ("127.0.0.1", 18768):
            return paramiko.OPEN_SUCCEEDED
        return paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED


def serve(listener, server_key, identity):
    with listener.accept()[0] as sock, paramiko.Transport(sock) as transport:
        transport.add_server_key(server_key)
        transport.start_server(server=Station(identity))
        for op, status, body in [
            ("access", 401, {"error": "配对码无效"}),
            ("pair", 200, {"token": "fixture-token"}),
            ("logout", 200, {}),
        ]:
            with transport.accept(10) as channel:
                stream = channel.makefile("rb")
                assert stream.readline().startswith(b"POST /api ")
                headers = {}
                while line := stream.readline().strip():
                    key, value = line.split(b": ", 1)
                    headers[key.lower()] = value
                assert headers[b"host"] == b"127.0.0.1:18768"
                assert headers.get(b"x-session") == (b"fixture-token" if op == "logout" else None)
                assert json.loads(stream.read(int(headers[b"content-length"])))["op"] == op
                data = json.dumps(body).encode()
                channel.sendall(
                    f"HTTP/1.1 {status} Test\r\nContent-Length: {len(data)}\r\n\r\n".encode() + data
                )


def main():
    with tempfile.TemporaryDirectory() as tmp, socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        listener.settimeout(20)
        port = listener.getsockname()[1]
        root = Path(tmp)
        server_key = paramiko.RSAKey.generate(2048)
        identity = paramiko.RSAKey.generate(2048)
        identity.write_private_key_file(str(root / "key"))
        (root / "known").write_text(
            f"[127.0.0.1]:{port} {server_key.get_name()} {server_key.get_base64()}\n"
        )
        (root / "config").write_text(
            f"Host *\n IdentityAgent none\n IdentitiesOnly yes\n IdentityFile {root}/key\n"
            f" UserKnownHostsFile {root}/known\n GlobalKnownHostsFile /dev/null\n"
        )
        with ThreadPoolExecutor(1) as pool:
            result = pool.submit(serve, listener, server_key, identity)
            subprocess.run(
                [
                    "go",
                    "test",
                    "-count=1",
                    "-tags",
                    "fixture",
                    "-run",
                    "^TestLoopbackSSH$",
                    "-timeout",
                    "18s",
                ],
                cwd=Path(__file__).parent,
                check=True,
                env=dict(
                    os.environ,
                    STATION_FIXTURE_CONFIG=str(root / "config"),
                    STATION_FIXTURE_PORT=str(port),
                ),
            )
            result.result()


if __name__ == "__main__":
    main()
