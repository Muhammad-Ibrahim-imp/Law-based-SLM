from scripts.resolve_courtlistener_candidates import resolve
from scripts import resolve_courtlistener_candidates as resolver
from urllib.error import HTTPError


def test_resolver_looks_up_the_actual_cluster():
    def fetch(config, field, ids):
        if config == 'L-opinions':
            assert field == 'id' and ids == [100]
            return [{'id': 100, 'cluster_id': 25, 'type': 'lead'}]
        assert field == 'cluster_id' and ids == [25]
        if config == 'L-cases':
            return [{'cluster_id': 25, 'case_name': 'Case'}]
        return [{'cluster_id': 25, 'volume': 123}]

    row, = resolve([100], fetch)
    assert row['opinion_id'] == 100 and row['cluster_id'] == 25
    assert row['citations'] == [{'cluster_id': 25, 'volume': 123}]


def test_retry_after_transient_failure(monkeypatch):
    from io import BytesIO

    responses = iter([HTTPError('https://example.org', 503, 'Unavailable', {}, None), BytesIO(b'{"rows": []}')])

    def open_page(*args, **kwargs):
        result = next(responses)
        if isinstance(result, HTTPError):
            raise result
        return result

    monkeypatch.setattr(resolver, 'urlopen', open_page)
    monkeypatch.setattr(resolver, 'sleep', lambda _: None)
    assert resolver.read_page('https://example.org') == {'rows': []}
