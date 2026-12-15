import json

import pytest

from scripts.import_ny_court_materials import match_body
from scripts.import_ny_matrimonial_capture import SECTIONS, URL, extract


def test_matcher_checks_body_and_rejects_shared_header():
    body = ' '.join(f'{x} finding supports the proceeding for this particular case' for x in ['left', 'right'] * 25)
    assert match_body(body, body)
    assert not match_body('Same header ' + 'other facts ' * 150, 'Same header ' + body)


def test_matrimonial_capture_keeps_exact_sections():
    text = '\n'.join(f'Section {section} Heading\n' + 'Rule body. ' * 70 for section in SECTIONS)
    text += '\nSection 202.17 Unrelated\nMust stay outside the preceding rule.'
    rows = extract(json.dumps({'url': URL, 'text': text}))
    assert set(rows) == SECTIONS.keys()
    assert all('Must stay outside' not in block for block in rows.values())
    with pytest.raises(ValueError, match='Missing sections'):
        extract(json.dumps({'url': URL, 'text': 'Section 202.17 Unrelated'}))
