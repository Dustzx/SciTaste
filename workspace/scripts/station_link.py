"""Foreground, outbound-only SciTaste presence client. No shell or research API."""

import argparse
import getpass
import json
import re
import time
import urllib.error
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def call(origin, op, data, key=None):
    if not re.fullmatch(r"(?:https://[a-zA-Z0-9.-]+|http://127\.0\.0\.1)(?::[0-9]{1,5})?", origin):
        raise ValueError("需要 HTTPS 服务地址或本机回环地址")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(origin + "/v1/" + op, json.dumps(data).encode(), headers)
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as res:
        return json.loads(res.read(2048))


def run(origin):
    print("登记到", origin, "。仅报告在线状态。退出后停止。")
    ticket = getpass.getpass("粘贴本人账号生成的两分钟连接码 ").strip()
    try:
        device = call(origin, "redeem", {"invite": ticket})
    except (OSError, ValueError):
        raise SystemExit("登记失败。请检查服务地址或重新生成连接码。") from None
    print("已登记。按 Ctrl+C 退出。", flush=True)
    while True:
        try:
            call(origin, "heartbeat", {"node": device["node"], "protocol": "1"}, device["key"])
        except urllib.error.HTTPError as error:
            if error.code in (401, 403):
                raise SystemExit("登记已被撤销。") from None
            print("服务暂不可用。稍后重试。")
        except (OSError, ValueError):
            print("连接中断。稍后重试。")
        time.sleep(30)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("origin", nargs="?", default="http://127.0.0.1:18769")
    try:
        run(parser.parse_args().origin)
    except KeyboardInterrupt:
        pass
