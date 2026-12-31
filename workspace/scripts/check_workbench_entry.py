"""Verify local-only workbench links using a disposable workspace on a random port."""
from pathlib import Path
import argparse
import tempfile
import threading
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
import check_personal_desktop_ui as ui


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--screenshot", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        ui.tw.STORE = Path(tmp)
        with ui.ThreadingHTTPServer(("127.0.0.1", 0), ui.Silent) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            browser = pw.chromium.launch()
            try:
                page = browser.new_page(viewport={"width": 1230, "height": 738})
                fixture = f"http://127.0.0.1:{server.server_port}"

                def forward(route):
                    url = urlsplit(route.request.url)
                    if url.netloc not in {"127.0.0.1:8765", "workspace.example"}:
                        return route.abort()
                    response = route.fetch(url=fixture + url.path + ("?" + url.query if url.query else ""))
                    route.fulfill(response=response)

                page.route("**/*", forward)
                for origin, count in [("http://127.0.0.1:8765", 2), ("http://workspace.example", 0)]:
                    page.goto(origin + "/#/desktop")
                    page.locator(".sd-page").wait_for(timeout=10000)
                    links = page.locator('a[href="http://127.0.0.1:18768/"]')
                    assert links.count() == count
                    if count:
                        assert links.last.get_attribute("rel") == "noopener noreferrer"
                        if args.screenshot:
                            page.screenshot(path=args.screenshot)
                print("PASS workbench links on local desktop only")
            finally:
                browser.close()
                server.shutdown()


if __name__ == "__main__":
    main()
