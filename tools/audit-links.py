"""Check published external citations and media sources with bounded HTTP GETs."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
from http.client import HTTPException
import json
from pathlib import Path
import re
import subprocess
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


CAPTIONS = {
    "available": "متاح",
    "missing": "مفقود (404 أو 410)",
    "blocked": "وصول محجوب أو يتطلب تصريحًا",
    "temporary": "عطل مؤقت أو تعذّر الاتصال",
    "redirect": "تحويل يحتاج إلى مراجعة",
    "review": "استجابة تحتاج إلى مراجعة",
}
HOST = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z][a-z0-9-]*", re.ASCII)
REQUEST_TIMEOUT = 5
MAX_PROVIDERS = 4


def public_url(value):
    if not value or any(ord(char) < 32 for char in value):
        return None
    try:
        parsed = urlsplit(value)
        hostname = (parsed.hostname or "").encode("idna").decode("ascii")
        if (parsed.scheme not in {"https", "http"} or not HOST.fullmatch(hostname)
                or hostname.endswith((".localhost", ".local", ".internal"))
                or parsed.username is not None or parsed.port not in {None, 443 if parsed.scheme == "https" else 80}):
            return None
    except ValueError:
        return None
    path = quote(parsed.path or "/", safe="/%:@!$&'()*+,;=")
    query = quote(parsed.query, safe="/%:?@!$&'()*+,;=")
    return urlunsplit((parsed.scheme, hostname, path, query, ""))


def provider(url):
    return urlsplit(url).hostname.removeprefix("www.")


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.section = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "body":
            self.section = attrs.get("data-page")
        if tag == "a":
            url = public_url(attrs.get("href"))
        elif tag in {"audio", "video", "source", "iframe"}:
            url = public_url(attrs.get("src"))
        else:
            return
        if url:
            self.links.add(url)


def collect(site):
    locations = defaultdict(set)
    pages_by_section = defaultdict(set)
    for path in sorted(site.rglob("*.html")):
        relative = path.relative_to(site)
        page = "/" + relative.as_posix()
        if relative.name == "index.html":
            page = page.removesuffix("index.html")
        parser = References()
        parser.feed(path.read_text(encoding="utf-8"))
        if parser.section:
            pages_by_section[parser.section].add(page)
        for url in parser.links:
            locations[url].add(page)

    script = Path(__file__).with_name("link-sources.cjs")
    records = json.loads(subprocess.check_output(["node", str(script), str(site)], text=True))
    for section, reference in records:
        url = public_url(reference)
        if url and section in pages_by_section:
            locations[url].update(pages_by_section[section])
    return locations


class SourceRedirect(HTTPRedirectHandler):
    max_redirections = 4

    def redirect_request(self, request, stream, code, message, headers, target):
        target = public_url(target)
        if not target or provider(target) != provider(request.full_url):
            raise HTTPError(request.full_url, code, "redirect requires review", headers, stream)
        return super().redirect_request(request, stream, code, message, headers, target)


def classify(code):
    if 200 <= code < 300:
        return "available"
    if 300 <= code < 400:
        return "redirect"
    if code in {404, 410}:
        return "missing"
    if code in {401, 403, 451}:
        return "blocked"
    if code in {408, 425, 429} or 500 <= code < 600:
        return "temporary"
    return "review"


def check(url, opener):
    # Close as soon as the headers arrive. Never download a recording or follow a site beyond its cited URL.
    request = Request(url, headers={"User-Agent": "Zad-Link-Audit/1.0"})
    try:
        with opener.open(request, timeout=REQUEST_TIMEOUT) as response:
            return {"state": classify(response.status), "http_status": response.status, "final_url": response.geturl()}
    except HTTPError as error:
        with error:
            result = {"state": classify(error.code), "http_status": error.code, "final_url": error.geturl()}
            if result["state"] == "redirect" and error.headers.get("Location"):
                result["location"] = error.headers["Location"]
            return result
    except URLError as error:
        return {"state": "temporary", "detail": type(error.reason).__name__}
    except (OSError, HTTPException, UnicodeError) as error:
        return {"state": "temporary", "detail": type(error).__name__}


def run_checks(locations):
    grouped = defaultdict(list)
    for url in sorted(locations):
        grouped[provider(url)].append(url)

    def check_provider(urls):
        opener = build_opener(SourceRedirect())
        return [{"url": url, "pages": sorted(locations[url]), **check(url, opener)} for url in urls]

    # Keep simultaneous requests to each provider at one.
    with ThreadPoolExecutor(max_workers=MAX_PROVIDERS) as pool:
        results = [row for batch in pool.map(check_provider, grouped.values()) for row in batch]
    return sorted(results, key=lambda row: row["url"])


def report(results, output):
    generated = datetime.now(timezone.utc).isoformat(timespec="seconds")
    counts = Counter(row["state"] for row in results)
    counts = {state: counts[state] for state in CAPTIONS}
    output.mkdir(parents=True, exist_ok=True)
    (output / "report.json").write_text(json.dumps({"checked_at": generated, "counts": counts, "links": results},
                                                 ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# فحص روابط زاد", "", f"فُحص {len(results)} رابطًا في `{generated}`.", "",
             "| النتيجة | العدد |", "| --- | ---: |"]
    lines.extend(f"| {caption} | {counts[state]} |" for state, caption in CAPTIONS.items())
    lines.extend(["", "يتضمن `report.json` الروابط جميعها والصفحات التي تستخدمها."])
    for state, caption in CAPTIONS.items():
        if state == "available" or not counts[state]:
            continue
        lines.extend(["", f"## {caption}", ""])
        matches = [row for row in results if row["state"] == state]
        for row in matches[:60]:
            code = row.get("http_status", row.get("detail", ""))
            pages = "، ".join(f"`{page}`" for page in row["pages"][:6])
            extra = f"، و{len(row['pages']) - 6} صفحات أخرى" if len(row["pages"]) > 6 else ""
            lines.append(f"- <code>{escape(row['url'])}</code> · {code} · {pages}{extra}")
        if len(matches) > 60:
            lines.append(f"- يعرض التقرير الكامل {len(matches) - 60} نتيجة إضافية في هذه الفئة.")
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=Path("docs"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    locations = collect(args.site)
    if not locations:
        parser.error("No external links found in the generated site")
    print(f"Checking {len(locations)} external links", flush=True)
    results = run_checks(locations)
    report(results, args.output)
    print(f"Reports written to {args.output}", flush=True)


if __name__ == "__main__":
    main()
