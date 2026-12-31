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
    if op in ("feed", "skills", "login", "logout", "post"):
        headers["Origin"] = origin
    if key:
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(origin + "/v1/" + op, json.dumps(data).encode(), headers)
    handlers = [NoRedirect()]
    if origin.startswith("http://127.0.0.1"):
        handlers.append(urllib.request.ProxyHandler({}))
    with urllib.request.build_opener(*handlers).open(req, timeout=10) as res:
        return json.loads(res.read(131072 if op in ("feed", "skills") else 2048))


def confirm(origin, device, access, request, prompt=input):
    if not re.fullmatch("[0-9a-f]{32}", request):
        return
    check = access.challenge(request)
    if not check:
        return
    entered = prompt(
        "授权本人浏览器查看历史与对话 8 小时。输入工作台 8 位确认码。回车拒绝 "
    ).strip()
    approve = entered.lower() == check
    try:
        result = call(origin, "consume", dict(node=device["node"], request=request), device["key"])
        if result.get("confirmed") is not True:
            approve = False
    except (OSError, ValueError):
        access.decide(request, check, False)
        print("请求失效或无法核对账号。未授权。", flush=True)
        return
    applied = access.decide(request, check, approve)
    print("已确认。请返回浏览器。" if applied and approve else "未授权。", flush=True)


def run(origin, access=None):
    print("登记到", origin, "。", "仅报告在线状态。" if not access else "每次连接须在本机确认。")
    ticket = getpass.getpass("粘贴本人账号生成的两分钟连接码 ").strip()
    try:
        device = call(origin, "redeem", {"invite": ticket})
    except (OSError, ValueError):
        raise SystemExit("登记失败。请检查服务地址或重新生成连接码。") from None
    print("已登记。按 Ctrl+C 退出。", flush=True)
    while True:
        try:
            mode = bool(access and access.mode() == "private")
            status = call(
                origin,
                "heartbeat",
                {"node": device["node"], "protocol": "2" if mode else "1"},
                device["key"],
            )
            if mode and status.get("request"):
                confirm(origin, device, access, status["request"])
        except urllib.error.HTTPError as error:
            if error.code in (401, 403):
                raise SystemExit("登记已被撤销。") from None
            print("服务暂不可用。稍后重试。")
        except (OSError, ValueError):
            print("连接中断。稍后重试。")
        time.sleep(5 if access else 30)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("origin", nargs="?", default="http://127.0.0.1:18769")
    parser.add_argument(
        "--approve",
        action="store_true",
        help="Confirm private browser connections on this Linux workstation",
    )
    args = parser.parse_args()
    access = None
    if args.approve:
        import sys
        from pathlib import Path

        clients = Path(__file__).resolve().parents[2] / "clients"
        if not sys.platform.startswith("linux") or not (clients / "station_access.py").is_file():
            parser.error("请在 Linux 工作站完整源码目录中启用连接确认")
        sys.path.insert(0, str(clients))
        from station_access import Access

        access = Access(clients / ".local/workbench")
        if access.mode() != "private":
            parser.error("请先在设备与连接中启用私有工作站")
    try:
        run(args.origin, access)
    except (KeyboardInterrupt, EOFError):
        pass
