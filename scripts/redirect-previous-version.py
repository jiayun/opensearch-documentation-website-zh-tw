#!/usr/bin/env python3
"""Keep links shared from the 3.9 site working after the 3.10 cutover."""
from html import escape
from pathlib import Path
from urllib.parse import quote

current = Path('_site/3.10')
previous = Path('_site/3.9')
prefix = '/opensearch-documentation-website-zh-tw/3.10/'
assert (current / 'index.html').is_file(), 'build 3.10 before generating redirects'

# Only pages are redirected. Search assets and navigation fragments belong to
# the new site. Preserve search query strings and section links on navigation.
routes = [path.relative_to(current).as_posix()
          for path in current.rglob('*.html')
          if path.relative_to(current).parts[0] not in {'assets', 'pagefind'}]
for path in routes:
    route = path.removesuffix('index.html') if Path(path).name == 'index.html' else path
    target = escape(prefix + quote(route))
    page = previous / path
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(f'''<!doctype html>
<html lang="zh-TW"><meta charset="utf-8"><title>OpenSearch 3.10</title>
<meta name="robots" content="noindex"><link rel="canonical" href="{target}">
<script>location.replace(document.querySelector('link[rel=canonical]').href + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0;url={target}"><a href="{target}">OpenSearch 3.10</a>
<footer><a href="{prefix}licenses/">授權與來源</a></footer></html>
''', encoding='utf-8')
print(f'Generated {len(routes)} redirects from 3.9 to 3.10.')
