#!/usr/bin/env python3
"""
清空所有 6 个索引中的数据，保留索引结构
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

import logging
from utils.es_client import ESClient, clear_all_indices
from constants import INDICES

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Connecting to Elasticsearch...")
    es = ESClient()
    if not es.ping():
        logger.error("Cannot connect to Elasticsearch")
        exit(1)
    logger.info("Connected successfully")

    logger.info("Clearing all indices...")
    clear_all_indices(es, INDICES)

    logger.info("Done! All indices cleared, index structure preserved.")
    for name, index in INDICES.items():
        logger.info(f"  - {name}: {index} → cleared")


if __name__ == "__main__":
    main()
