#!/usr/bin/env python3
"""Regenerate the search index, CSV, compact JSON and shop reference from one file."""
import argparse
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
DB = DATA / 'ramen-database.json'
STATUS = dict(candidate='候選', reported_closed='有停業報導', needs_review='待查', duplicate='重複')
FIELDS = (
    'id name city district address mrt broth_types specialties price_min price_max '
    'price_avg wait_time rating tags notes source badge status duplicate_of '
    'source_title source_url source_scope source_checked previous_name'
).split()
COMPACT = dict(ensure_ascii=False, separators=(',', ':'))


def validate(db):
    rows = db['shops']
    by_id = {s['id']: s for s in rows}
    if not rows or len(by_id) != len(rows) or len(rows) != db['meta']['count']:
        raise ValueError('Check unique ids and meta.count')
    if db['meta']['candidates'] != sum(s['status'] == 'candidate' for s in rows):
        raise ValueError('Update meta.candidates to match the candidate records')
    for key, s in by_id.items():
        if not key or any(c in key for c in '|`\r\n') or s['status'] not in STATUS:
            raise ValueError(f'Invalid id or status at {key}')
        if not all(s.get(k) for k in ('name', 'city', 'district', 'address', 'source', 'broth_types')):
            raise ValueError(f'Missing shop details at {key}')
        if not (0 < s['price_min'] <= s['price_avg'] <= s['price_max']):
            raise ValueError(f'Check price range at {key}')
        if s['status'] == 'duplicate':
            canonical = by_id.get(s.get('duplicate_of'))
            if not canonical or canonical['status'] == 'duplicate' or any(
                    s[k] != canonical[k] for k in ('city', 'district', 'address')):
                raise ValueError(f'Check duplicate target at {key}')
        if any(k in s for k in ('source_url', 'source_title', 'source_checked', 'source_scope')):
            url = urlsplit(s['source_url'])
            if url.scheme != 'https' or not url.hostname or not s['source_title'] or not s['source_scope']:
                raise ValueError(f'Check article link and supporting evidence at {key}')
            date.fromisoformat(s['source_checked'])


def spreadsheet(rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=FIELDS, extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    for shop in rows:
        writer.writerow({k: '|'.join(v) if isinstance(v, list) else v for k, v in shop.items()})
    return buf.getvalue()


def clean(value):
    return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', '、').replace('\n', ' ')


def menu_summary(shop):
    items = [*shop['broth_types'], *shop['specialties'].split('|')]
    labels = dict.fromkeys(item.strip() for item in items if item.strip())
    return '、'.join(labels)


def reference(db):
    lines = ['# 店家索引', '', '由 `scripts/sync_data.py` 根據主檔產生。更新時請編輯 [JSON](../data/ramen-database.json)。',
             '', '僅「候選」可用於推薦。價格是原始估計，查閱日僅限連結旁的欄位。出發前請確認分店仍營業與菜單。'
             '原始標籤未附原文時，無法核實逐店細節。詳見[出處說明](../SOURCES.md)。']
    city = None
    for s in sorted(db['shops'], key=lambda r: (r['city'], r['district'], r['name'])):
        if city != s['city']:
            city = s['city']
            lines.extend(['', '## ' + clean(city), '', '| 狀態 | 店名與 ID | 地址 | 湯頭與品項 | 估價 NT$ | 原始標籤及補查 |',
                          '|---|---|---|---|---|---|'])
        status = STATUS[s['status']]
        if s.get('duplicate_of'):
            status += ' → ' + s['duplicate_of']
        source = clean(s['source'])
        if s.get('source_url'):
            source += f" · [{clean(s['source_title'])}]({s['source_url']}) {s['source_checked']} · {clean(s['source_scope'])}"
        lines.append(f"| {status} | {clean(s['name'])} `{s['id']}` | {clean(s['district'] + s['address'])} | "
                     f"{clean(menu_summary(s))} | "
                     f"{s['price_min']}–{s['price_max']} | {source} |")
    return '\n'.join(lines) + '\n'


def generated():
    db = json.loads(DB.read_text(encoding='utf-8'))
    validate(db)
    rows = db['shops']
    aliases = dict(n='name', c='city', d='district', a='address', m='mrt', b='broth_types',
                   p='price_avg', lo='price_min', hi='price_max', r='rating', w='wait_time',
                   t='tags', s='specialties', bg='badge')
    index = [{**{key: s[attr] for key, attr in aliases.items()},
              **{k: s[k] for k in FIELDS[FIELDS.index('status'):] + ['source', 'id'] if k in s}}
             for s in rows]
    js = 'const S = [\n' + ',\n'.join(json.dumps(s, **COMPACT) for s in index) + '\n];\n'
    files = {DATA / 'ramen-database-min.json': json.dumps(db, **COMPACT),
             DATA / 'ramen-shops.csv': spreadsheet(rows), DATA / 'shop-data.js': js,
             ROOT / 'references/shops-detailed.md': reference(db)}
    site = ROOT / 'website/index.html'
    page = site.read_text(encoding='utf-8')
    for path in [DATA / 'shop-data.js', DATA / 'ramen-shops.csv', DB, ROOT / 'website/finder.js']:
        content = files[path].encode() if path in files else path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()[:12]
        pattern = re.escape(path.name) + r'(?:\?v=[a-f0-9]+)?(?=")'
        page, n = re.subn(pattern, path.name + '?v=' + digest, page)
        if n != 1:
            raise ValueError(f'Expected one asset link for {path.name}')
    files[site] = page
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail on stale files without writing')
    check = parser.parse_args().check
    stale = []
    for path, text in generated().items():
        if not path.exists() or path.read_bytes() != text.encode():
            if check:
                stale.append(str(path.relative_to(ROOT)))
            else:
                path.write_bytes(text.encode())
                print('Updated', path.relative_to(ROOT))
    if stale:
        raise SystemExit('Run python scripts/sync_data.py to update ' + ', '.join(stale))
    print('Derived files match the source database.')


if __name__ == '__main__':
    main()
