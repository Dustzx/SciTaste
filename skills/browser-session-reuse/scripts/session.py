"""Read-only, bounded HTTPS access with authorized local Chrome cookies in memory."""

import argparse
import hashlib
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit


class ScopeError(ValueError):
    pass


def hosts(values):
    result = frozenset(v.lower() for v in values)
    if not result or any(
        not re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?", v) or "." not in v or ".." in v
        for v in result
    ):
        raise ScopeError("Use exact DNS hostnames without URL, port or wildcard")
    return result


def validate_url(url, allowed):
    p = urlsplit(url)
    if p.scheme != "https" or p.hostname not in allowed or p.username or p.password:
        raise ScopeError("HTTPS URL outside explicit scope")
    if p.port not in (None, 443):
        raise ScopeError("Only standard HTTPS port is supported")
    return p


class ExactCookiePolicy(http.cookiejar.DefaultCookiePolicy):
    def __init__(self, domains):
        super().__init__(strict_ns_domain=self.DomainStrictNonDomain)
        self.domains = hosts(domains)

    def return_ok(self, cookie, request):
        p = urlsplit(request.full_url)
        return (
            p.scheme == "https"
            and p.hostname in self.domains
            and cookie.domain.lstrip(".").lower() in self.domains
            and super().return_ok(cookie, request)
        )


def load_cookies(domains, cookie_file=None):
    """Dependency imported only when actually reading an authorized browser profile."""
    import browser_cookie3

    domains = hosts(domains)
    jar = http.cookiejar.CookieJar(policy=ExactCookiePolicy(domains))
    for domain in sorted(domains):
        kwargs = {"domain_name": domain}
        if cookie_file:
            kwargs["cookie_file"] = str(cookie_file)
        source = browser_cookie3.chrome(**kwargs)
        for c in source:
            if c.domain.lstrip(".").lower() in domains and not c.is_expired():
                jar.set_cookie(c)
    if not list(jar):
        raise ScopeError("No unexpired cookies in the specified domain/profile")
    return jar


def playwright_cookies(jar, domains):
    """Convert to host-only cookies; preserve path and explicitly allowed host scope."""
    domains = hosts(domains)
    result = {}
    for c in jar:
        source = c.domain.lstrip(".").lower()
        if source not in domains or c.is_expired():
            continue
        for host in domains:
            if host != source and not (c.domain_specified and host.endswith("." + source)):
                continue
            # Domain without leading dot is a host-only cookie in Playwright/Chromium.
            item = {
                "name": c.name,
                "value": c.value,
                "domain": host,
                "path": c.path or "/",
                "secure": bool(c.secure),
                "httpOnly": c.has_nonstandard_attr("HttpOnly"),
            }
            if c.expires is not None:
                item["expires"] = c.expires
            same_site = c.get_nonstandard_attr("SameSite")
            if same_site and str(same_site).lower() in {"strict", "lax", "none"}:
                item["sameSite"] = str(same_site).capitalize()
            result[(host, item["path"], c.name)] = item
    return list(result.values())


class ScopedRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, domains):
        self.domains = hosts(domains)

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_url(newurl, self.domains)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def read(url, jar, domains, *, max_bytes=65536, timeout=25, range_start=None):
    domains = hosts(domains)
    validate_url(url, domains)
    if not 1 <= max_bytes <= 4 * 1024 * 1024 or not 0 < timeout <= 60:
        raise ValueError("Invalid read budget")
    if range_start is not None and (not isinstance(range_start, int) or range_start < 0):
        raise ValueError("Invalid range start")
    # Even externally supplied jars are forced through the same host policy.
    jar.set_policy(ExactCookiePolicy(domains))
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar), ScopedRedirect(domains)
    )
    headers = {"Accept-Encoding": "identity"}
    if range_start is not None:
        headers["Range"] = f"bytes={range_start}-{range_start + max_bytes - 1}"
    with opener.open(urllib.request.Request(url, headers=headers), timeout=timeout) as r:
        validate_url(r.geturl(), domains)
        if range_start is not None:
            expected = f"bytes {range_start}-"
            if r.status != 206 or not r.headers.get("Content-Range", "").startswith(expected):
                raise ValueError("Range response not honored")
        # At most one extra byte is read to detect truncation; never buffer a full large file.
        raw = r.read(max_bytes + 1)
        body = raw[:max_bytes]
        result = {
            "http_status": r.status,
            "bytes_retained": len(body),
            "byte_limit": max_bytes,
            "truncated": len(raw) > max_bytes,
            "sha256": hashlib.sha256(body).hexdigest(),
            "content_type": r.headers.get_content_type(),
            "verification": "transport_only",
            "cookies_persisted": False,
        }
    return body, result


def verify(body, result, *, json_field=None, json_value=None, text=None):
    if json_field is not None:
        if result["truncated"]:
            raise ValueError("Cannot verify truncated JSON")
        data = json.loads(body)
        if not isinstance(data, dict) or data.get(json_field) != json_value:
            raise ValueError("Expected JSON marker absent")
        result["verification"] = "expected_json_marker_matched"
    if text is not None:
        if text not in body.decode("utf-8"):
            raise ValueError("Expected text marker absent")
        result["verification"] = "expected_text_marker_matched"
    # Marker verification is task-specific; transport success alone is never authentication.
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--domain", action="append", required=True)
    parser.add_argument("--cookie-file", type=Path)
    parser.add_argument("--deps", type=Path)
    parser.add_argument("--max-bytes", type=int, default=65536)
    parser.add_argument("--timeout", type=float, default=25)
    parser.add_argument("--range-start", type=int)
    parser.add_argument("--expect-json-field")
    parser.add_argument("--expect-json-value")
    parser.add_argument("--expect-text")
    args = parser.parse_args()
    if (args.expect_json_field is None) != (args.expect_json_value is None):
        parser.error("JSON marker requires both field and value")
    if args.deps:
        sys.path.insert(0, str(args.deps.resolve()))
    try:
        allowed = hosts(args.domain)
        validate_url(args.url, allowed)  # Before reading any browser cookies.
        jar = load_cookies(allowed, args.cookie_file)
        body, result = read(
            args.url,
            jar,
            allowed,
            max_bytes=args.max_bytes,
            timeout=args.timeout,
            range_start=args.range_start,
        )
        verify(
            body,
            result,
            json_field=args.expect_json_field,
            json_value=args.expect_json_value,
            text=args.expect_text,
        )
        print(json.dumps(result))
    except Exception as exc:
        # Exception messages and request/response URLs can contain signed credentials.
        result = {"error_type": type(exc).__name__, "verification": "not_verified"}
        if isinstance(exc, urllib.error.HTTPError):
            result["http_status"] = exc.code
        print(json.dumps(result))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
