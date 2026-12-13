"""Validate the public static site without requesting production URLs."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1] / "public"
SITE = "https://getdcpfp.online/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.meta, self.ids = {}, set()
        self.links, self.canonical, self.schemas = [], [], []
        self.title = self.h1 = ""
        self.capture = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "meta":
            self.meta[attrs.get("name") or attrs.get("property")] = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs["href"])
        if tag in ("title", "h1") or (tag == "script" and attrs.get("type") == "application/ld+json"):
            self.capture, self.text = tag, ""
        for key in ("src", "href"):
            if key in attrs and attrs.get("rel") != "canonical":
                self.links.append(attrs[key])

    def handle_data(self, data):
        if self.capture:
            self.text += data

    def handle_endtag(self, tag):
        if tag != self.capture:
            return
        if tag == "script":
            self.schemas.append(json.loads(self.text))
        else:
            assert not getattr(self, tag), f"Duplicate {tag}"
            setattr(self, tag, " ".join(self.text.split()))
        self.capture = None


pages = {urljoin(SITE, p.relative_to(ROOT).as_posix().removesuffix("index.html")): Page(p)
         for p in ROOT.rglob("index.html")}
locations = ElementTree.parse(ROOT / "sitemap.xml").findall(".//{*}loc")
assert sorted(item.text for item in locations) == sorted(pages), "Sitemap differs from public pages"
robots = (ROOT / "robots.txt").read_text()
assert f"Sitemap: {SITE}sitemap.xml" in robots.splitlines()
seen_titles, seen_descriptions = set(), set()
edges = {}
for url, page in pages.items():
    assert page.canonical == [url] and page.meta.get("og:url") == url, url
    assert page.h1 and page.title and page.title not in seen_titles, url
    seen_titles.add(page.title)
    description = page.meta.get("description")
    assert description and description not in seen_descriptions, url
    seen_descriptions.add(description)
    assert "noindex" not in page.meta.get("robots", "").lower(), url
    for key in ("og:title", "og:description", "og:image", "twitter:card"):
        assert page.meta.get(key), (url, key)
    assert page.schemas, url
    if page.meta["og:type"] == "article":
        post = next(item for item in page.schemas if item["@type"] == "BlogPosting")
        assert post["headline"] == page.h1 and post["mainEntityOfPage"] == url, url
        assert post["image"] == page.meta["og:image"] and post["author"]["name"], url
    edges[url] = set()
    for link in [*page.links, page.meta["og:image"]]:
        target = urlsplit(urljoin(url, link))
        if target.netloc != urlsplit(SITE).netloc:
            continue
        dest = urljoin(SITE, target.path)
        if dest in pages:
            edges[url].add(dest)
            assert not target.fragment or target.fragment in pages[dest].ids, (url, link)
        else:
            assert not target.path.endswith("index.html"), (url, link)
            assert (ROOT / target.path.lstrip("/")).is_file(), (url, link)

found, pending = set(), {SITE}
while pending:
    current = pending.pop()
    found.add(current)
    pending.update(edges[current] - found)
assert found == set(pages), f"Orphan pages: {set(pages) - found}"
print(f"SEO checks passed for {len(pages)} pages, including sitemap, metadata and internal links.")
