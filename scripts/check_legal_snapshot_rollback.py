"""Verify two Qdrant snapshots through a temporary alias without running a model."""
import argparse
import json
from uuid import uuid4

from qdrant_client import models

from legal_rag.search import SearchService


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    endpoint = parser.add_mutually_exclusive_group(required=True)
    endpoint.add_argument('--path')
    endpoint.add_argument('--url')
    parser.add_argument('previous', help='Previous collection version, without legal_ prefix')
    parser.add_argument('candidate', help='Candidate collection version, without legal_ prefix')
    args = parser.parse_args()
    if args.previous == args.candidate:
        parser.error('choose two distinct collection versions')
    alias = f'legal_rollback_check_{uuid4().hex}'
    service = SearchService(path=args.path, url=args.url, collection=alias)
    results = []
    try:
        for version in (args.previous, args.candidate, args.previous):
            service.rollback_snapshot(version)
            target = next(a.collection_name for a in service.client.get_aliases().aliases if a.alias_name == alias)
            count = service.client.count(alias, exact=True).count
            if target != service._version_name(version) or not count or count != service.client.count(target, exact=True).count:
                raise RuntimeError(f'alias verification failed for {version}')
            results.append({'collection': target, 'points': count})
    finally:
        try:
            if any(a.alias_name == alias for a in service.client.get_aliases().aliases):
                service.client.update_collection_aliases([
                    models.DeleteAliasOperation(delete_alias=models.DeleteAlias(alias_name=alias))
                ])
        finally:
            service.client.close()
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
