"""Check repository-relative links in the user-facing Markdown and gallery."""

from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'!?\[[^\]\n]*\]\((<[^>]+>|[^\s)]+)(?:\s+"[^"]*")?\)')
FENCE = re.compile(r"^\s*(```+|~~~+)")


def prose(path):
    lines = []
    fence = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = FENCE.match(line)
        if match:
            marker = match[1]
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is None:
            lines.append(line)
    return "\n".join(lines)


@lru_cache(maxsize=None)
def anchors(path):
    result = set()
    for heading in re.findall(r"^#{1,6} +(.+?)\s*$", prose(path), re.MULTILINE):
        base = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
        anchor = base
        count = 0
        while anchor in result:
            count += 1
            anchor = f"{base}-{count}"
        result.add(anchor)
    return result


class GalleryLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        self.links.extend(value for key, value in attrs
                          if (tag, key) in {("a", "href"), ("img", "src")} and value)


def check(path, link):
    url = urlsplit(link.strip("<>"))
    prefix = next((prefix for prefix in ("/lrbarrall/GeneReticarta/blob/main/",
                                          "/lrbarrall/GeneReticarta/tree/main/")
                   if url.path.startswith(prefix)), None)
    if url.hostname == "github.com" and prefix is not None:
        target = (ROOT / unquote(url.path[len(prefix):])).resolve()
    elif url.hostname == "lrbarrall.github.io" and url.path.startswith("/GeneReticarta/"):
        target = (ROOT / "docs" / unquote(url.path.removeprefix("/GeneReticarta/"))).resolve()
        if url.path.endswith("/"):
            target /= "index.html"
    elif url.scheme or url.netloc:
        return None
    else:
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
    if not target.is_relative_to(ROOT) or not target.exists():
        return f"{path.relative_to(ROOT)}: missing target {link}"
    if url.fragment and target.suffix == ".md" and unquote(url.fragment) not in anchors(target):
        return f"{path.relative_to(ROOT)}: missing heading {link}"
    return None


def main():
    sources = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md")),
               *sorted((ROOT / "examples").glob("*/README.md"))]
    gallery = ROOT / "docs/index.html"
    parser = GalleryLinks()
    parser.feed(gallery.read_text(encoding="utf-8"))
    links = [(path, link) for path in sources for link in LINK.findall(prose(path))]
    links.extend((gallery, link) for link in parser.links)
    errors = [error for path, link in links if (error := check(path, link))]
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked links in {len(sources) + 1} onboarding and example documents.")


if __name__ == "__main__":
    main()
