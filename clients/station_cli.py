"""Local administrator commands. These are never dispatched from browser requests."""

import argparse
import json
import time
from urllib.request import build_opener, ProxyHandler


def doctor(access):
    import linux_accounts as accounts

    try:
        accounts.binary()
        installed = True
    except (OSError, ValueError):
        installed = False
    try:
        with build_opener(ProxyHandler({})).open("http://127.0.0.1:18768/", timeout=2) as res:
            online = res.status == 200 and b"SciTaste" in res.read(4096)
    except OSError:
        online = False
    return dict(
        deployment=access.mode(),
        webReachable=online,
        binding="loopback",
        browserGrants=len(access.grants()),
        privatePairing=access.mode() == "private",
        platformLoginRequired=False,
        cloudConnected=False,
        codexInstalled=installed,
        aiAccountSelected=bool(accounts.selected_account()),
    )


def main(directory, factory):
    p = argparse.ArgumentParser(prog="scitaste-workbench")
    commands = p.add_subparsers(required=True, dest="command")
    commands.add_parser("serve", help="启动回环服务")
    commands.add_parser("manage", help="打开设备与连接窗口")
    commands.add_parser("doctor", help="检查本地部署和依赖")
    commands.add_parser("devices", help="查看有效的浏览器配对")
    commands.add_parser("revoke", help="撤销单个配对").add_argument("id")
    commands.add_parser("mode", help="查询或设置部署模式").add_argument(
        "value", nargs="?", choices=("local", "private")
    )
    pair = commands.add_parser("pair", help="签发一次性配对码")
    pair.add_argument("--private", action="store_true", help="签发私有工作站配对码，默认仅可查看")
    scopes = pair.add_mutually_exclusive_group()
    scopes.add_argument("--read-only", action="store_true")
    scopes.add_argument("--chat", action="store_true")
    commands.add_parser("cloud-preview", help="离线查看未来登记消息的字段，不联网")
    args = p.parse_args()
    if args.command == "cloud-preview":
        from station_presence import preview

        print(json.dumps(preview(), indent=2))
        return
    from station_access import Access

    access = Access(directory)
    if args.command == "manage":
        try:
            import station_manager
        except ImportError:
            p.error("请安装 python3-gi 和 gir1.2-gtk-3.0，或使用 devices 管理设备")
        station_manager.main(access)
    elif args.command == "serve":
        with factory() as httpd:
            httpd.serve_forever()
    elif args.command == "pair":
        scope = "read" if args.read_only or (args.private and not args.chat) else "chat"
        try:
            print(access.issue("private" if args.private else "local", scope))
        except ValueError as exc:
            p.error(str(exc))
    elif args.command == "mode":
        if args.value:
            access.configure(args.value)
        print(access.mode())
    elif args.command == "devices":
        rows = access.grants()
        if not rows:
            print("暂无有效浏览器配对")
        for row in rows:
            print(
                row["id"],
                row["kind"],
                row["scope"],
                time.strftime("%Y-%m-%d %H:%M", time.localtime(row["expires"])),
            )
    elif args.command == "revoke":
        if not access.revoke(args.id):
            p.error("未找到对应配对")
        print("已撤销")
    elif args.command == "doctor":
        print(json.dumps(doctor(access), indent=2))
