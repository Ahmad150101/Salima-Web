from pathlib import Path
from urllib.parse import urlparse
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
BASE = "https://catalog.ahmad150.com"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}

tree = ET.parse(ROOT / "sitemap.xml")
urls = [node.text for node in tree.findall("sm:url/sm:loc", NS)]
assert len(urls) == 44 and len(set(urls)) == 44

titles, descriptions = {}, {}
for url in urls:
    path = urlparse(url).path
    file = ROOT / (path.lstrip("/") or "index.html")
    if path != "/" and path.endswith("/"):
        file /= "index.html"
    text = file.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", text).group(1)
    desc = re.search(r'<meta name="description" content="(.*?)">', text).group(1)
    canonical = re.search(r'<link rel="canonical" href="(.*?)">', text).group(1)
    assert canonical == url, (file, canonical, url)
    assert text.count('rel="alternate" hreflang=') == 3, file
    assert '<meta name="robots" content="index,follow,max-image-preview:large">' in text
    assert '"@type": "Product"' not in text
    assert "/brands.html" not in text and "/brands/" not in text
    titles.setdefault(title, []).append(file)
    descriptions.setdefault(desc, []).append(file)
    for target in re.findall(r'(?:href|src)="(/[^"]+)"', text):
        target = target.split("#", 1)[0].split("?", 1)[0]
        if not target or target == "/":
            local = ROOT / "index.html"
        else:
            local = ROOT / target.lstrip("/")
            if target.endswith("/"):
                local /= "index.html"
        assert local.exists(), (file, target)
    for payload in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text):
        json.loads(payload)

assert all(len(files) == 1 for files in titles.values()), titles
assert all(len(files) == 1 for files in descriptions.values()), descriptions

ar_home = (ROOT / "index.html").read_text(encoding="utf-8")
en_home = (ROOT / "en/index.html").read_text(encoding="utf-8")
assert "<title>شركة سليمة | المحارم والمنتجات الغذائية</title>" in ar_home
assert "<title>Salima | Tissues, Rice, Oils &amp; Canned Goods</title>" in en_home
assert "<h1>سليمة <em>— لكل بيت. لكل يوم.</em></h1>" in ar_home
assert "<h1>Salima <em>— Every home. Every day.</em></h1>" in en_home
for text in (ar_home, en_home):
    payload = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', text).group(1))
    organization, website = payload["@graph"]
    assert organization == {
        "@context": "https://schema.org", "@type": "Organization",
        "@id": f"{BASE}/#organization", "name": "سليمة",
        "alternateName": ["Salima", "شركة سليمة", "سليمة للمنتجات الورقية", "Salima Paper Products"],
        "url": f"{BASE}/", "logo": f"{BASE}/assets/images/logo.png"
    }
    assert website["@id"] == f"{BASE}/#website"
    assert website["name"] == "سليمة"
    assert website["alternateName"] == ["Salima", "شركة سليمة", "Salima Catalog"]

brand_files = [ROOT / "brands.html", ROOT / "en/brands.html", *ROOT.glob("brands/*.html"), *ROOT.glob("en/brands/*.html")]
assert len(brand_files) == 20
for file in brand_files:
    text = file.read_text(encoding="utf-8")
    assert '<meta name="robots" content="noindex,follow">' in text
    assert 'rel="canonical"' not in text and 'rel="alternate"' not in text

robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
assert "User-agent: *\nAllow: /" in robots and f"Sitemap: {BASE}/sitemap.xml" in robots
print("SEO/link validation PASS: 44 indexable URLs, 20 crawlable noindex brand pages")
