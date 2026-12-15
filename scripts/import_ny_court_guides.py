"""Import official NY court referral records and inventory linked materials."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse

from legal_rag.ingest import Source, ingest


def official(url):
    parsed = urlparse(url)
    return parsed.scheme == 'https' and parsed.hostname in {'www.nycourts.gov', 'webfiles.nycourts.gov'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('captures', type=Path)
    parser.add_argument('--corpus', type=Path, default=Path('data/legal_corpus'))
    args = parser.parse_args()
    catalog = {}
    for name in ['filing', 'ny-county', *(f'evidence-{n}' for n in range(1, 13))]:
        data = json.loads((args.captures / f'browser-ny-{name}.json').read_bytes())
        url = data['url']
        if not official(url) or not data['text']:
            raise ValueError(f'Invalid official capture: {name}')
        title = data['title'].removesuffix(' | New York Courts')
        links = {href: label.strip() for label, href in data['links'] if label.strip() and official(href)}
        if name.startswith('evidence-'):
            links = {href: label for href, label in links.items()
                     if '/judges/evidence/' in href.casefold() and urlparse(href).path.casefold().endswith('.pdf')}
            if not links:
                raise ValueError(f'No evidence entries found for {name}')
        elif name == 'filing':
            links = {href: label for href, label in links.items()
                     if '/divorce-resources/' in href or '/help/family-issues-divorce/' in href}
        catalog[name] = {'url': url, 'title': title, 'links': links, 'kind': 'official referral index'}
        if name == 'ny-county':
            # shortcut: local referrals stay in the catalog until retrieval can filter by named court.
            catalog[name]['court'] = 'New York County Supreme Court, Civil Term'
            continue
        summary = (f'Official New York Courts referral. {title}. Use the linked publisher page for the current '
                   'instructions or evidence materials. This index supplies source links and does not state a legal rule.')
        if name == 'filing':
            summary = ('Derived summary of the official filing guide. To start an uncontested divorce, consult '
                       'the New York Supreme Court divorce packet and file the initiating papers and notices with '
                       'the County Clerk. The guide points to the electronic-filing county list and provides a '
                       'separate guide to serving the defendant. Check the county and current forms with the clerk.')
        else:
            summary += ' Topics listed by the publisher: ' + '; '.join(links.values()) + '.'
        source = Source('NY', 'guides', url, 'New York Unified Court System', 'guide',
                        'family' if name == 'filing' else 'both',
                        'Source links and independently written referral text; linked documents retain their own terms.')
        payload = json.dumps(catalog[name], ensure_ascii=False).encode()
        ingest('NY', 'guides', [source], args.corpus,
               lambda *_: [(f'NY Courts: {title}', summary, 'unknown', None,
                            {'derived': True, 'guide_kind': 'referral'})], lambda _: payload)
    target = args.corpus / 'ny-court-referrals.json'
    target.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Indexed {len(catalog) - 1} statewide referrals; cataloged {len(catalog)} publisher pages')


if __name__ == '__main__':
    main()
