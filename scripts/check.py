"""Validate Hugo output without accessing the network."""
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.page = page

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in ('href', 'src') or not value:
                continue
            url = urlsplit(urljoin('/' + self.page.as_posix(), value))
            if url.scheme or url.netloc:
                continue
            path = root / unquote(url.path).lstrip('/')
            if not (path.is_file() or (path / 'index.html').is_file()):
                errors.append(f'{self.page}: missing {value}')


root = Path(sys.argv[1])
errors = []
for lang in ['en', 'zh']:
    home = root / lang / "index.html"
    if home.is_file() and f"/{lang}/index.xml" not in home.read_text().split("<main>")[-1]:
        errors.append(f"Missing homepage content for {lang}")
    for name in ['index.html', 'blog/index.html', 'index.xml']:
        if not (root / lang / name).is_file():
            errors.append(f'Missing {lang}/{name}')
for path in root.rglob('*'):
    rel = path.relative_to(root)
    if 'originals' in rel.parts:
        errors.append(f'Original photo directory in build: {rel}')
    if path.suffix == '.html':
        Links(rel).feed(path.read_text())
    if path.suffix == '.xml':
        ElementTree.parse(path)
if errors:
    sys.exit('\n'.join(errors))
print('Both languages, local links, images and XML checked.')
