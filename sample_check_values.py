#!/usr/bin/env python3
"""Sample check that impression > click > conversion for the same creative+date+hour"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from elasticsearch import Elasticsearch
from constants import ES_HOST, ES_USERNAME, ES_PASSWORD, INDICES

es = Elasticsearch(ES_HOST, basic_auth=(ES_USERNAME, ES_PASSWORD))

# First get all conversion records, then get the corresponding impression and click
query = {
    "size": 20,
    "query": {
        "term": {
            "data_type": 4
        }
    }
}

result = es.search(index=INDICES['ad_stat_data'], body=query)

print("Sampling records that have conversion (so must also have click and impression):\n")
print(f"{'creative':>8} {'date':>10} {'hour':>4} {'impression':>10} {'click':>8} {'conversion':>10} {'imp > click':>10} {'click > conv':>10} {'OK?':>5}")
print("-" * 85)

errors = 0
checked = 0

for conv_hit in result['hits']['hits']:
    conv_source = conv_hit['_source']
    creative_id = conv_source['advertiser_id']
    data_date = conv_source['data_date']
    data_hour = conv_source['data_hour']

    # Find corresponding impression and click
    query_bulk = {
        "query": {
            "bool": {
                "must": [
                    {"term": {"creative_id": conv_source['creative_id']}},
                    {"term": {"data_date": data_date}},
                    {"term": {"data_hour": data_hour}}
                ]
            }
        },
        "size": 3
    }

    bulk_result = es.search(index=INDICES['ad_stat_data'], body=query_bulk)
    values = {}
    for hit in bulk_result['hits']['hits']:
        values[hit['_source']['data_type']] = hit['_source']['data_value']

    if 1 in values and 2 in values and 4 in values:
        imp = values[1]
        click = values[2]
        conv = values[4]
        ok1 = imp > click
        ok2 = click > conv
        ok = ok1 and ok2
        status = "✓ OK" if ok else "✗ FAIL"
        if not ok:
            errors += 1
        print(f"{conv_source['creative_id']:>8} {data_date:>10} {data_hour:>4} {imp:>10} {click:>8} {conv:>10} {str(ok1):>10} {str(ok2):>10} {status}")
        checked += 1

print("\n" + "-" * 85)
print(f"Checked {checked} samples that have all three types present")
if errors == 0:
    print(f"✅ All {checked} samples pass: impression > click > conversion")
else:
    print(f"❌ {errors} errors found")
