#!/usr/bin/env python3
"""Copy the shared blocks (head links, menu, footer) from index.html into every page.

Edit the menu or footer in index.html only, then run:  python3 sync_layout.py
Each page keeps its own <title>, description and content; only the text between
<!-- shared:NAME --> and <!-- /shared:NAME --> is replaced. The menu item for the
page's own folder is marked as the current page.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
BLOCK = re.compile(r"<!-- shared:(\w+) -->.*?<!-- /shared:\1 -->", re.S)
ACTIVE = ' active" aria-current="page"'
# Paths are relative (so the site works under hiddenhelp.github.io/website/ as well as at a
# domain root). index.html's are relative to the root; a page one folder down needs "../".
LOCAL = re.compile(r'((?:href|src|poster)=")(?![a-z]+:|#|\.\./)(?:\./)?([^"]*)"')


def rebase(block):
    return LOCAL.sub(lambda m: f'{m.group(1)}../{m.group(2)}"', block)


def mark_current(header, href):
    header = header.replace(ACTIVE, '"')
    return header.replace(f'class="nav-link" href="{href}"', f'class="nav-link{ACTIVE} href="{href}"', 1)


def sync(page_text, shared, href):
    def swap(m):
        block = rebase(shared[m.group(1)])
        return mark_current(block, href) if m.group(1) == "header" else block
    return BLOCK.sub(swap, page_text)


def main():
    source = (ROOT / "index.html").read_text()
    shared = {m.group(1): m.group(0) for m in BLOCK.finditer(source)}
    for page in sorted(ROOT.glob("*/index.html")):
        text = page.read_text()
        if "<!-- shared:header -->" not in text:
            continue  # e.g. a redirect page
        new = sync(text, shared, f"../{page.parent.name}/")
        if new != text:
            page.write_text(new)
            print("updated", page.relative_to(ROOT))


def selftest():
    shared = {"header": '<!-- shared:header --><a class="nav-link active" aria-current="page" href="./">H</a>'
                        '<a class="nav-link" href="about/">A</a><img src="img/x.png">'
                        '<a href="https://e.org/">E</a><a href="mailto:a@b">M</a><!-- /shared:header -->'}
    page = "x<!-- shared:header -->old<!-- /shared:header -->y"
    out = sync(page, shared, "../about/")
    assert out.startswith("x<!-- shared:header -->") and out.endswith("<!-- /shared:header -->y"), out
    assert 'class="nav-link" href="../"' in out, out
    assert f'class="nav-link{ACTIVE} href="../about/"' in out, out
    assert 'src="../img/x.png"' in out and 'href="https://e.org/"' in out and 'href="mailto:a@b"' in out, out


if __name__ == "__main__":
    selftest()
    main()
