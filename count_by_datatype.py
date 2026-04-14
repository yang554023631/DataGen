#!/usr/bin/env python3
"""Count records by data_type in ad_stat_data"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from elasticsearch import Elasticsearch
from constants import ES_HOST, ES_USERNAME, ES_PASSWORD, INDICES

es = Elasticsearch(ES_HOST, basic_auth=(ES_USERNAME, ES_PASSWORD))

# Count by data_type
query = {
    "size": 0,
    "aggs": {
        "by_data_type": {
            "terms": {
                "field": "data_type",
                "size": 10
            }
        }
    }
}

result = es.search(index=INDICES['ad_stat_data'], body=query)
buckets = result['aggregations']['by_data_type']['buckets']

type_names = {
    1: 'IMPRESSION (曝光)',
    2: 'CLICK (点击)',
    3: 'COST (消费)',
    4: 'CONVERSION (转化)',
}

print("Record count by data_type:")
print("-" * 40)
total = 0
counts = {}
for bucket in sorted(buckets, key=lambda x: x['key']):
    key = bucket['key']
    name = type_names.get(key, f"Unknown({key})")
    count = bucket['doc_count']
    counts[key] = count
    total += count
    print(f"{name:20} : {count:,}")

print("-" * 40)
print(f"Total: {total:,}")

if 1 in counts and 2 in counts and 4 in counts:
    print(f"\nRates:")
    ctr = (counts[2] / counts[1]) * 100
    cvr = (counts[4] / counts[2]) * 100
    print(f"Click-through rate (click/impression): {ctr:.2f}% (target ~2%)")
    print(f"Conversion rate (conversion/click): {cvr:.2f}% (target ~5%)")
