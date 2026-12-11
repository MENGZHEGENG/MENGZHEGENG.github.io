from html import escape
from pathlib import Path
from urllib.parse import quote


ORIGIN = "https://mengzhegeng.com"
SITE = Path("_site_cloudflare")
LEGACY_SITE = Path("_site_legacy")


def redirect_page(path):
    destination = escape(ORIGIN + quote(path), quote=True)
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Website moved</title>
<link rel="canonical" href="{destination}">
<script>
  const destination = new URL("{ORIGIN}");
  destination.pathname = location.pathname;
  destination.search = location.search;
  destination.hash = location.hash;
  location.replace(destination.href);
</script>
<noscript><meta http-equiv="refresh" content="0; url={destination}"></noscript>
<p>This website has moved. <a href="{destination}">Continue to mengzhegeng.com</a>.</p>
</html>
"""


if not (SITE / "index.html").is_file():
    raise SystemExit("The Cloudflare site build is missing its homepage.")

for source in SITE.rglob("*.html"):
    relative = source.relative_to(SITE)
    public_path = "/" + relative.as_posix()
    if relative.name == "index.html":
        public_path = public_path.removesuffix("index.html")
    if relative.as_posix() == "404.html":
        public_path = "/"
    output = LEGACY_SITE / relative
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(redirect_page(public_path), encoding="utf-8")

(LEGACY_SITE / "robots.txt").write_bytes((SITE / "robots.txt").read_bytes())
