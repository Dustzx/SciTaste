import concurrent.futures
import hashlib
import http.client
import json
import ssl
import threading
import unittest
from unittest.mock import patch

from pairing import Ticket, identity, IPv6Server
from server import Handler, ThreadingHTTPServer


class Pairing(unittest.TestCase):
    def test_one_use(self):
        ticket = Ticket("prefix:")
        self.assertFalse(ticket.consume(b"Bearer invalid"))
        nonce = ticket.issue().split(":")[1]
        auth = ("Bearer " + nonce).encode()
        self.assertFalse(ticket.consume(b"Bearer different"))
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            self.assertEqual(sum(pool.map(ticket.consume, [auth] * 10)), 1)
        self.assertIsNone(ticket.issue())
        ticket.renew()
        self.assertNotEqual(ticket.issue(), "prefix:" + nonce)
        self.assertFalse(ticket.consume(auth))

    def test_expiration(self):
        t = Ticket("")
        with patch("pairing.time.monotonic", return_value=1):
            old = t.issue()
        with patch("pairing.time.monotonic", return_value=181):
            self.assertFalse(t.consume(("Bearer " + old).encode()))
            self.assertNotEqual(old, t.issue())

    def test_same_certificate_and_session(self):
        ctx, pin = identity(["127.0.0.1", "::1"])
        ticket = Ticket("")
        auth = "Bearer " + ticket.issue()
        for cls, address in [(ThreadingHTTPServer, "127.0.0.1"), (IPv6Server, "::1")]:
            with cls((address, 0), Handler) as server:
                server.socket = ctx.wrap_socket(
                    server.socket, server_side=True, do_handshake_on_connect=False
                )
                server.ticket = ticket
                server.auth = b"Bearer test-key"
                server.agents = {"demo": None}
                threading.Thread(target=server.serve_forever, daemon=True).start()

                def post(path, credential):
                    # Loopback fixture pins the generated certificate before sending.
                    c = http.client.HTTPSConnection(
                        address,
                        server.server_port,
                        context=ssl._create_unverified_context(),
                        timeout=4,
                    )
                    c.connect()
                    self.assertEqual(hashlib.sha256(c.sock.getpeercert(True)).hexdigest(), pin)
                    c.request("POST", path, "{}", {"Authorization": credential})
                    r = c.getresponse()
                    return r.status, json.loads(r.read())

                try:
                    self.assertEqual(post("/agents", auth)[0], 401)
                    self.assertEqual(post("/probe", "")[0], 200)
                    if address == "127.0.0.1":
                        self.assertEqual(
                            post("/pair", auth), (200, dict(key="test-key", agents=["demo"]))
                        )
                    self.assertEqual(post("/pair", auth)[0], 401)
                    self.assertEqual(post("/agents", "Bearer test-key"), (200, ["demo"]))
                finally:
                    server.shutdown()
