"""Probe a running SciTaste hub on loopback without credentials or test writes."""

import argparse
import http.client
import json


def probe(port, origin=None):
    origin = origin or f"http://127.0.0.1:{port}"
    for path in ("/", "/hub.js", "/v1/news", "/v1/skills", "/v1/feed"):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
        try:
            if path.startswith("/v1/"):
                connection.request(
                    "POST", path, b"{}", {"Origin": origin, "Content-Type": "application/json"}
                )
            else:
                connection.request("GET", path)
            response = connection.getresponse()
            if response.status != 200:
                raise RuntimeError(f"{path} returned HTTP {response.status}")
            raw = response.read(1048577)
            if not raw or len(raw) > 1048576:
                raise RuntimeError(f"Unexpected response size for {path}")
            if path.startswith("/v1/"):
                field = {"/v1/news": "news", "/v1/skills": "skills", "/v1/feed": "dimensions"}[path]
                items = json.loads(raw)[field]
                if not isinstance(items, list) or (field != "news" and not items):
                    raise RuntimeError(f"Invalid {field} in {path}")
            elif (b"SciTaste" if path == "/" else b"/v1/") not in raw:
                raise RuntimeError(f"Unexpected page for {path}")
        finally:
            connection.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=18769)
    parser.add_argument("--origin", help="Configured origin when behind an HTTPS proxy")
    args = parser.parse_args()
    probe(args.port, args.origin)
    print("SciTaste hub OK (page, script, news, skills, feed)")
