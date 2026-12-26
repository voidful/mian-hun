"""取出使用者 KML 的新地點，產生獨立待審檔。"""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

DB = Path(__file__).resolve().parents[1] / 'data/ramen-database.json'


def parse_kml(kml_path):
    for placemark in ET.parse(kml_path).iterfind('.//{*}Placemark'):
        name = (placemark.findtext('{*}name') or '').strip()
        raw = (placemark.findtext('{*}Point/{*}coordinates') or '').strip()
        if not name or not raw:
            continue
        try:
            lon, lat = map(float, raw.split(',')[:2])
        except ValueError:
            continue
        if -180 <= lon <= 180 and -90 <= lat <= 90:
            yield {'name': name, 'latitude': lat, 'longitude': lon,
                   'description': placemark.findtext('{*}description') or '',
                   'status': 'needs_review'}


def review_rows(path, database):
    known = {s['name'] for s in database['shops']}
    seen = set()
    for row in parse_kml(path):
        key = (row['name'], row['latitude'], row['longitude'])
        if key not in seen:
            seen.add(key)
            row['same_name_in_database'] = row['name'] in known
            yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kml', type=Path)
    parser.add_argument('--output', type=Path, default=Path('ramen-kml-review.json'))
    args = parser.parse_args()
    try:
        db = json.loads(DB.read_text(encoding='utf-8'))
        items = list(review_rows(args.kml, db))
        with args.output.open('x', encoding='utf-8') as out:
            json.dump(items, out, ensure_ascii=False, indent=2)
            out.write('\n')
    except (ET.ParseError, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f'{len(items)} 筆待查地點已寫入 {args.output}，主檔未變更。')


if __name__ == '__main__':
    main()
