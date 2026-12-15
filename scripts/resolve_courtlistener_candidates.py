"""Join CourtListener opinion IDs to case clusters and citations in a public metadata mirror."""
import argparse
import json
import re
from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


DATASET = 'zalizedata/us-court-opinions-dockets-judges-dataset'


def read_page(url):
    for delay in (2, 8, 20, None):
        try:
            with urlopen(url, timeout=45) as response:
                return json.load(response)
        except (URLError, TimeoutError) as error:
            if delay is None or isinstance(error, HTTPError) and error.code not in {429, 502, 503, 504}:
                raise
            sleep(delay)


def fetch(config, field, ids):
    for start in range(0, len(ids), 16):
        group = ids[start:start + 16]
        offset = 0
        while True:
            query = urlencode(dict(dataset=DATASET, config=config, split='train', length=100, offset=offset,
                                   where=' OR '.join(f'"{field}"={value}' for value in group)))
            page = read_page(f'https://datasets-server.huggingface.co/filter?{query}')
            rows = page['rows']
            if page.get('partial') or not rows and offset < page['num_rows_total']:
                raise ValueError(f'incomplete metadata result for {config}')
            for item in rows:
                row = item['row']
                if row[field] not in group:
                    raise ValueError(f'filter returned an unexpected ID for {config}')
                yield row
            offset += len(rows)
            if offset >= page['num_rows_total']:
                break


def resolve(ids, fetch_rows=fetch):
    opinions = {row['id']: row for row in fetch_rows('L-opinions', 'id', ids)}
    clusters = sorted({row['cluster_id'] for row in opinions.values()})
    cases = {row['cluster_id']: row for row in fetch_rows('L-cases', 'cluster_id', clusters)}
    citations = {}
    for row in fetch_rows('L-citations', 'cluster_id', clusters):
        citations.setdefault(row['cluster_id'], []).append(row)
    return [dict(opinion_id=i, cluster_id=o['cluster_id'], opinion_type=o.get('type'),
                 case=cases.get(o['cluster_id']), citations=citations.get(o['cluster_id'], []),
                 verification='public_metadata_match_only') for i, o in sorted(opinions.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text(encoding='utf-8'))
    ids = sorted({int(row['doc_id'][3:]) for domain in inventory.values() for row in domain['candidates']
                  if re.fullmatch(r'cl:[0-9]+', row['doc_id'])})
    if not ids:
        parser.error('the inventory has no CourtListener opinion IDs')
    result = resolve(ids)
    temp = args.output.with_suffix('.tmp.json')
    temp.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    temp.replace(args.output)
    print(f'Resolved {len(result)}/{len(ids)} opinion IDs; {sum(bool(row["citations"]) for row in result)} with citations')


if __name__ == '__main__':
    main()
