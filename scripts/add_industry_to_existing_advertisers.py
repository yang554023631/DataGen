#!/usr/bin/env python3
"""
Migration script to add industry field to existing advertiser records in Elasticsearch
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import random
import logging
from typing import List, Dict, Any

from utils.es_client import ESClient
from constants import INDUSTRY_LIST, INDICES

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_all_advertisers(es: ESClient) -> List[Dict[str, Any]]:
    """Get all advertiser records from ES"""
    client = es.get_client()
    index_name = INDICES['advertiser']

    if not client.indices.exists(index=index_name):
        logger.warning(f"Index {index_name} does not exist")
        return []

    # Use scroll to get all records
    result = client.search(
        index=index_name,
        query={"match_all": {}},
        size=1000,
        scroll='1m'
    )

    scroll_id = result['_scroll_id']
    hits = result['hits']['hits']
    all_hits = list(hits)

    while len(hits) > 0:
        result = client.scroll(scroll_id=scroll_id, scroll='1m')
        scroll_id = result['_scroll_id']
        hits = result['hits']['hits']
        all_hits.extend(hits)

    logger.info(f"Found {len(all_hits)} advertiser records")
    return all_hits


def add_industry_to_advertisers(es: ESClient, hits: List[Dict[str, Any]]) -> int:
    """Add industry field to each advertiser and update in ES"""
    client = es.get_client()
    index_name = INDICES['advertiser']

    updated_count = 0

    for hit in hits:
        doc_id = hit['_id']
        source = hit['_source']

        # Skip if already has industry field
        if 'industry' in source:
            logger.debug(f"Advertiser {doc_id} already has industry field, skipping")
            continue

        # Assign random industry
        industry = random.choice(INDUSTRY_LIST)

        # Update the document
        client.update(
            index=index_name,
            id=doc_id,
            doc={"industry": industry},
            refresh=True
        )
        updated_count += 1

    logger.info(f"Updated {updated_count} advertiser records with industry field")
    return updated_count


def verify_migration(es: ESClient) -> bool:
    """Verify all advertisers have the industry field"""
    client = es.get_client()
    index_name = INDICES['advertiser']

    if not client.indices.exists(index=index_name):
        logger.warning(f"Index {index_name} does not exist, nothing to verify")
        return True

    # Search for documents WITHOUT industry field
    result = client.search(
        index=index_name,
        query={
            "bool": {
                "must_not": {
                    "exists": {
                        "field": "industry"
                    }
                }
            }
        },
        size=0
    )

    missing_count = result['hits']['total']['value']

    if missing_count == 0:
        logger.info("✓ All advertisers have industry field - migration successful")
        return True
    else:
        logger.error(f"❌ Migration incomplete: {missing_count} advertisers still missing industry field")
        return False


def main():
    logger.info("Starting advertiser industry field migration...")

    # Initialize ES client
    es = ESClient()
    if not es.ping():
        logger.error("Cannot connect to Elasticsearch")
        sys.exit(1)
    logger.info("Connected to Elasticsearch successfully")

    # Get all advertisers
    advertisers = get_all_advertisers(es)

    if not advertisers:
        logger.info("No advertisers found, nothing to migrate")
        return

    # Add industry field
    updated = add_industry_to_advertisers(es, advertisers)

    if updated > 0:
        # Verify migration
        verify_migration(es)
    else:
        logger.info("No advertisers needed updating")

    logger.info("Migration complete!")


if __name__ == "__main__":
    main()
