# 独立浏览器与代理

需要动态页面时读取。本流程使用用户已授权的本机登录，不启动持久 profile，也不操作桌面。

`session.py` 的 `load_cookies(domains, cookie_file=None)` 只选择允许域，`playwright_cookies(jar, domains)` 将 Cookie 限制在明确允许的 host。必要的认证子域必须由任务确认后显式列出，不能泛化到全部子域。仅 Cookie 的会话可能不足以复用依赖设备证明、localStorage 或挑战的站点；不要复制整个 profile 来掩盖失败。

```python
import asyncio
import os
from urllib.parse import urlsplit, unquote
from playwright.async_api import async_playwright
from session import load_cookies, playwright_cookies, hosts, validate_url


async def inspect(target_url, allowed_hosts, cookie_file=None):
    allowed_hosts = hosts(allowed_hosts)
    validate_url(target_url, allowed_hosts)
    jar = load_cookies(allowed_hosts, cookie_file)
    cookies = playwright_cookies(jar, allowed_hosts)
    # 明确启用证书校验，避免继承宿主的关闭选项。
    os.environ["NODE_TLS_REJECT_UNAUTHORIZED"] = "1"
    proxy_url = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    proxy = None
    if proxy_url:
        parsed = urlsplit(proxy_url)
        if parsed.scheme not in {"http", "https", "socks5"} or not parsed.hostname:
            raise ValueError("Unsupported proxy configuration")
        host = "[" + parsed.hostname + "]" if ":" in parsed.hostname else parsed.hostname
        proxy = {"server": f"{parsed.scheme}://{host}" + (f":{parsed.port}" if parsed.port else "")}
        if parsed.username is not None:
            proxy["username"] = unquote(parsed.username)
            proxy["password"] = unquote(parsed.password or "")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, proxy=proxy)
        try:
            context = await browser.new_context(accept_downloads=True)
            await context.add_cookies(cookies)
            del cookies, jar
            page = await context.new_page()
            await page.goto(target_url, wait_until="domcontentloaded", timeout=30000)
            # 按实际站点核项目标识和预期元素；不要只凭状态码。
            await page.get_by_role("treeitem").first.wait_for(timeout=30000)
            # 此处只读核验；写入必须属于当前用户已授权范围。
        finally:
            await browser.close()
```

示例中的文件树适用于文档编辑器，其他页面替换为真实验证条件。先校验目标 URL 为允许 host 的 HTTPS；对浏览器发出的其他站点请求不注入凭据。代理代码只是显式代理场景示例：本地绕过规则、SOCKS 支持及代理认证以当前环境实际能力为准，不打印包含凭据的代理 URL。

不要打开 tracing/HAR 或导出 storage_state；调试截图也应只保留必要内容，避开账户菜单、分享链接与敏感数据。关闭临时浏览器不等于注销用户原浏览器。
