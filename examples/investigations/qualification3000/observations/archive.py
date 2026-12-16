"""Public historical aggregates only. No request is made by the offline audit."""
import datetime as dt
import hashlib
import json
import os
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import urlsplit, urljoin, urldefrag

INDEX = 'https://wikitech.wikimedia.org/wiki/Category:Incident_documentation'
ENDPOINT = 'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate'
PROJECTS = ('en', 'es', 'de')
UA = 'ORCIRA-Core-Research/1.0 (https://orcira.org/; offline aggregate study)'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(file, data):
    with file.open('xb') as out:
        out.write(data)


def feeds():
    for year in range(2016, 2026):
        for lang in PROJECTS:
            yield f'{lang}-{year}.json', f'{ENDPOINT}/{lang}.wikipedia.org/all-access/user/hourly/{year}010100/{year}123123'


class Category(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.pages, self.links = set(), set()
        self.feed(raw.decode('utf-8'))
        self.close()
        require(len(self.links) <= 1 and self.pages, 'unexpected category format')

    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        href = dict(attrs).get('href', '')
        if href.startswith('/wiki/Incidents/'):
            self.pages.add(href)
        if 'pagefrom=' in href and href.endswith('#mw-pages'):
            url = urldefrag(urljoin(INDEX, href)).url
            parts = urlsplit(url)
            require((parts.scheme, parts.netloc, parts.path) == ('https', 'wikitech.wikimedia.org', '/w/index.php')
                    and parts.query.startswith('title=Category:Incident_documentation&pagefrom=')
                    and '&' not in parts.query.split('pagefrom=')[1], 'unrecognized category pagination')
            self.links.add(url)


def collect(folder):
    folder.mkdir(exist_ok=True, mode=0o700)
    def fetch(name, url):
        dest, meta = folder / name, folder / (name + '.receipt')
        if dest.exists():
            raw = dest.read_bytes()
            receipt = json.loads(meta.read_bytes())
            require(receipt['url'] == url and receipt['sha256'] == sha(raw), 'changed original')
            return raw
        for wait in (1.1, 10, 35):
            time.sleep(wait)
            cmd = ['curl', '--silent', '--show-error', '--fail', '--proto', '=https',
                   '--max-time', '45', '--max-filesize', '5000000', '-A', UA, url]
            response = subprocess.run(cmd, capture_output=True)
            if response.returncode == 0 and response.stdout:
                break
            with (folder / 'errors.log').open('a') as log:
                print(name, response.returncode, response.stderr.decode()[:110], file=log)
        require(response.returncode == 0 and response.stdout, 'unavailable snapshot ' + name)
        raw = response.stdout
        now = dt.datetime.now(dt.timezone.utc).isoformat()
        save(dest, raw)
        save(meta, json.dumps(dict(url=url, sha256=sha(raw), retrieved=now)).encode())
        print(name, len(raw), flush=True)
        return raw
    walk(fetch)
    for name, url in feeds():
        fetch(name, url)


def walk(fetch):
    url = INDEX
    seen, pages = set(), set()
    count = 0
    while url:
        require(len(seen) < 20 and url not in seen, 'unexpected index cycle')
        page = Category(fetch(f'category-{len(seen)}.html', url))
        seen.add(url)
        count += len(page.pages)
        pages.update(page.pages)
        url = next(iter(page.links), None)
    return sorted(pages), count


if __name__ == '__main__':
    os.umask(0o077)
    collect(Path(sys.argv[1]))
