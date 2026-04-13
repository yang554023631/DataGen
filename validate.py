#!/usr/bin/env python3
"""
数据一致性验证脚本
验证所有业务约束：
1. 所有事实表的外键都能在维度表找到对应记录
2. ad_stat_audience 中 audience_type 和 audience_tag_value 匹配枚举规则
3. 每个 (creative + date + hour + data_type)，各 audience_type 拆分总和等于 ad_stat_data 总数
4. 所有 fact 数据的 data_date 在对应 adgroup 的 [start_time, end_time] 范围内
5. 层级状态一致性：上层异常 → 下层异常
6. 所有时间顺序：created_at ≤ updated_at，start_time < end_time
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

import logging
from datetime import datetime, date
from typing import Dict, Set, List, Any, Tuple

from elasticsearch import Elasticsearch, helpers

from constants import (
    ES_HOST, ES_USERNAME, ES_PASSWORD,
    INDICES, AUDIENCE_TAG_VALUES, AudienceType,
    AdvertiserStatus, CampaignStatus, AdGroupStatus, CreativeStatus
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Validator:
    def __init__(self):
        self.es = Elasticsearch(
            ES_HOST,
            basic_auth=(ES_USERNAME, ES_PASSWORD)
        )
        # Cache for dimension ids
        self.advertiser_ids: Set[int] = set()
        self.campaign_ids: Set[int] = set()
        self.adgroup_ids: Set[int] = set()
        self.creative_ids: Set[int] = set()
        # Cache for full dimension data
        self.advertiser_map: Dict[int, Dict[str, Any]] = {}
        self.campaign_map: Dict[int, Dict[str, Any]] = {}
        self.adgroup_map: Dict[int, Dict[str, Any]] = {}
        self.creative_map: Dict[int, Dict[str, Any]] = {}

    def load_dimension_ids(self) -> Tuple[int, int]:
        """加载所有维度ID，用于外键检查"""
        logger.info("Loading dimension IDs...")

        for hit in helpers.scan(self.es, index=INDICES['advertiser'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            adv_id = hit['_source']['advertiser_id']
            self.advertiser_ids.add(adv_id)
            self.advertiser_map[adv_id] = hit['_source']

        for hit in helpers.scan(self.es, index=INDICES['campaign'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            camp_id = hit['_source']['campaign_id']
            self.campaign_ids.add(camp_id)
            self.campaign_map[camp_id] = hit['_source']

        for hit in helpers.scan(self.es, index=INDICES['adgroup'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            ag_id = hit['_source']['ad_group_id']
            self.adgroup_ids.add(ag_id)
            self.adgroup_map[ag_id] = hit['_source']

        for hit in helpers.scan(self.es, index=INDICES['creative'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            cr_id = hit['_source']['creative_id']
            self.creative_ids.add(cr_id)
            self.creative_map[cr_id] = hit['_source']

        total = len(self.advertiser_ids) + len(self.campaign_ids) + len(self.adgroup_ids) + len(self.creative_ids)
        logger.info(f"Loaded {len(self.advertiser_ids)} advertisers, {len(self.campaign_ids)} campaigns, "
                    f"{len(self.adgroup_ids)} adgroups, {len(self.creative_ids)} creatives")
        return total, 0

    def validate_foreign_keys(self) -> Tuple[int, int]:
        """验证所有事实表外键存在"""
        logger.info("Validating foreign keys...")
        errors = 0
        total = 0

        # Check ad_stat_data
        for hit in helpers.scan(self.es, index=INDICES['ad_stat_data'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            total += 1
            source = hit['_source']
            if source['advertiser_id'] not in self.advertiser_ids:
                logger.error(f"ad_stat_data {hit['_id']}: advertiser_id {source['advertiser_id']} not found")
                errors += 1
            if source['campaign_id'] not in self.campaign_ids:
                logger.error(f"ad_stat_data {hit['_id']}: campaign_id {source['campaign_id']} not found")
                errors += 1
            if source['ad_group_id'] not in self.adgroup_ids:
                logger.error(f"ad_stat_data {hit['_id']}: ad_group_id {source['ad_group_id']} not found")
                errors += 1
            if source['creative_id'] not in self.creative_ids:
                logger.error(f"ad_stat_data {hit['_id']}: creative_id {source['creative_id']} not found")
                errors += 1

        # Check ad_stat_audience
        for hit in helpers.scan(self.es, index=INDICES['ad_stat_audience'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            total += 1
            source = hit['_source']
            if source['advertiser_id'] not in self.advertiser_ids:
                logger.error(f"ad_stat_audience {hit['_id']}: advertiser_id {source['advertiser_id']} not found")
                errors += 1
            if source['campaign_id'] not in self.campaign_ids:
                logger.error(f"ad_stat_audience {hit['_id']}: campaign_id {source['campaign_id']} not found")
                errors += 1
            if source['ad_group_id'] not in self.adgroup_ids:
                logger.error(f"ad_stat_audience {hit['_id']}: ad_group_id {source['ad_group_id']} not found")
                errors += 1
            if source['creative_id'] not in self.creative_ids:
                logger.error(f"ad_stat_audience {hit['_id']}: creative_id {source['creative_id']} not found")
                errors += 1

        logger.info(f"Foreign key validation: {errors} errors out of {total} records")
        return total, errors

    def validate_audience_tag_enum(self) -> Tuple[int, int]:
        """验证audience_type和audience_tag_value匹配"""
        logger.info("Validating audience tag enumeration...")
        errors = 0
        total = 0

        for hit in helpers.scan(self.es, index=INDICES['ad_stat_audience'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            total += 1
            source = hit['_source']
            at = source['audience_type']
            atv = source['audience_tag_value']
            if at not in AUDIENCE_TAG_VALUES:
                logger.error(f"Invalid audience_type {at}")
                errors += 1
            elif atv not in AUDIENCE_TAG_VALUES[at]:
                logger.error(f"Invalid audience_tag_value {atv} for audience_type {at}")
                errors += 1

        logger.info(f"Audience tag enumeration validation: {errors} errors out of {total} records")
        return total, errors

    def validate_statistical_consistency(self) -> Tuple[int, int]:
        """验证统计一致性：各受众拆分总和等于总数"""
        logger.info("Validating statistical consistency...")
        errors = 0
        total = 0

        # Get all ad_stat_data records
        for hit in helpers.scan(self.es, index=INDICES['ad_stat_data'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            total += 1
            source = hit['_source']
            key = (
                source['creative_id'],
                source['data_date'],
                source['data_hour'],
                source['data_type']
            )
            expected_total = source['data_value']

            # Query all audience records for this key
                # Using terms query
            query = {
                "query": {
                    "bool": {
                        "must": [
                            {"term": {"creative_id": key[0]}},
                            {"term": {"data_date": key[1]}},
                            {"term": {"data_hour": key[2]}},
                            {"term": {"data_type": key[3]}}
                        ]
                    }
                }
            }

            # Group by audience_type, sum per group
            aggs = {
                "by_audience_type": {
                    "terms": {"field": "audience_type"},
                    "aggregations": {"sum_value": {"sum": {"field": "data_value"}}}
                }
            }

            result = self.es.search(
                index=INDICES['ad_stat_audience'],
                query=query['query'],
                aggregations=aggs,
                size=0
            )

            buckets = result['aggregations']['by_audience_type']['buckets']
            for bucket in buckets:
                actual_sum = int(round(bucket['sum_value']['value']))
                # Each audience_type's sum should be exactly expected_total
                if actual_sum != expected_total:
                    logger.error(
                        f"Statistical inconsistency: creative={key[0]}, date={key[1]}, hour={key[2]}, type={key[3]}, "
                        f"audience_type={bucket['key']}: expected {expected_total}, got {actual_sum}"
                    )
                    errors += 1

        logger.info(f"Statistical consistency validation: {errors} errors out of {total} records")
        return total, errors

    def validate_date_range(self) -> Tuple[int, int]:
        """验证fact数据date在adgroup范围内"""
        logger.info("Validating fact date within adgroup range...")
        errors = 0
        total = 0

        for hit in helpers.scan(self.es, index=INDICES['ad_stat_data'], query={"query": {"match_all": {}}}, scroll="1m", size=1000):
            total += 1
            source = hit['_source']
            ad_group_id = source['ad_group_id']
            data_date = date.fromisoformat(source['data_date'])
            adgroup = self.adgroup_map[ad_group_id]
            ag_start = datetime.fromisoformat(adgroup['start_time']).date()
            ag_end = datetime.fromisoformat(adgroup['end_time']).date()

            if data_date < ag_start or data_date > ag_end:
                logger.error(
                    f"data_date {data_date} out of adgroup range [{ag_start}, {ag_end}] "
                    f"for ad_group_id {ad_group_id}"
                )
                errors += 1

        logger.info(f"Date range validation: {errors} errors out of {total} records")
        return total, errors

    def validate_hierarchy_state_consistency(self) -> Tuple[int, int]:
        """验证层级状态一致性：上层异常 → 下层异常"""
        logger.info("Validating hierarchy state consistency...")
        errors = 0
        total = 0

        # Check campaign inherits from advertiser
        for campaign in self.campaign_map.values():
            total += 1
            adv_status = campaign['advertiser_status']
            camp_status = campaign['status']
            if adv_status != AdvertiserStatus.NORMAL:
                # Advertiser abnormal, campaign should not be running
                if camp_status == CampaignStatus.RUNNING:
                    logger.error(
                        f"Campaign {campaign['campaign_id']}: advertiser is abnormal ({adv_status}), "
                        f"but campaign is running"
                    )
                    errors += 1

        # Check adgroup inherits from advertiser and campaign
        for adgroup in self.adgroup_map.values():
            total += 1
            adv_status = adgroup['advertiser_status']
            camp_status = self.campaign_map[adgroup['campaign_id']]['status']
            ag_status = adgroup['status']

            if adv_status != AdvertiserStatus.NORMAL:
                if ag_status == AdGroupStatus.RUNNING:
                    logger.error(
                        f"Adgroup {adgroup['ad_group_id']}: advertiser is abnormal ({adv_status}), "
                        f"but adgroup is running"
                    )
                    errors += 1

            if camp_status in [CampaignStatus.ARREARS, CampaignStatus.ABNORMAL, CampaignStatus.ENDED]:
                if ag_status == AdGroupStatus.RUNNING:
                    logger.error(
                        f"Adgroup {adgroup['ad_group_id']}: campaign is abnormal ({camp_status}), "
                        f"but adgroup is running"
                    )
                    errors += 1

        # Check creative inherits from all upper levels
        for creative in self.creative_map.values():
            total += 1
            adv_status = creative['advertiser_status']
            adgroup = self.adgroup_map[creative['ad_group_id']]
            ag_status = adgroup['status']
            camp_status = self.campaign_map[creative['campaign_id']]['status']
            cr_status = creative['status']

            if adv_status != AdvertiserStatus.NORMAL:
                if cr_status == CreativeStatus.RUNNING:
                    logger.error(
                        f"Creative {creative['creative_id']}: advertiser is abnormal ({adv_status}), "
                        f"but creative is running"
                    )
                    errors += 1

            if camp_status in [CampaignStatus.ARREARS, CampaignStatus.ABNORMAL, CampaignStatus.ENDED]:
                if cr_status == CreativeStatus.RUNNING:
                    logger.error(
                        f"Creative {creative['creative_id']}: campaign is abnormal ({camp_status}), "
                        f"but creative is running"
                    )
                    errors += 1

            if ag_status in [AdGroupStatus.REJECTED, AdGroupStatus.ENDED, AdGroupStatus.PAUSED]:
                if cr_status == CreativeStatus.RUNNING:
                    logger.error(
                        f"Creative {creative['creative_id']}: adgroup is abnormal ({ag_status}), "
                        f"but creative is running"
                    )
                    errors += 1

        logger.info(f"Hierarchy state consistency validation: {errors} errors out of {total} records")
        return total, errors

    def validate_time_order(self) -> Tuple[int, int]:
        """验证时间顺序：created_at ≤ updated_at，start_time < end_time"""
        logger.info("Validating time order...")
        errors = 0
        total = 0

        # Check advertisers
        for adv in self.advertiser_map.values():
            total += 1
            created = datetime.fromisoformat(adv['created_at'])
            updated = datetime.fromisoformat(adv['updated_at'])
            if created > updated:
                logger.error(f"Advertiser {adv['advertiser_id']}: created_at > updated_at")
                errors += 1

        # Check campaigns
        for camp in self.campaign_map.values():
            total += 1
            created = datetime.fromisoformat(camp['created_at'])
            updated = datetime.fromisoformat(camp['updated_at'])
            if created > updated:
                logger.error(f"Campaign {camp['campaign_id']}: created_at > updated_at")
                errors += 1

        # Check adgroups
        for ag in self.adgroup_map.values():
            total += 1
            created = datetime.fromisoformat(ag['created_at'])
            updated = datetime.fromisoformat(ag['updated_at'])
            if created > updated:
                logger.error(f"Adgroup {ag['ad_group_id']}: created_at > updated_at")
                errors += 1
            start = datetime.fromisoformat(ag['start_time'])
            end = datetime.fromisoformat(ag['end_time'])
            if start >= end:
                logger.error(f"Adgroup {ag['ad_group_id']}: start_time >= end_time")
                errors += 1

        # Check creatives
        for cr in self.creative_map.values():
            total += 1
            created = datetime.fromisoformat(cr['created_at'])
            updated = datetime.fromisoformat(cr['updated_at'])
            if created > updated:
                logger.error(f"Creative {cr['creative_id']}: created_at > updated_at")
                errors += 1

        logger.info(f"Time order validation: {errors} errors out of {total} records")
        return total, errors

    def run_all_validations(self):
        """运行所有验证"""
        if not self.es.ping():
            logger.error("Cannot connect to Elasticsearch")
            exit(1)

        logger.info("Starting data consistency validation...")
        self.load_dimension_ids()

        results = [
            ("Foreign Keys", self.validate_foreign_keys()),
            ("Audience Tag Enum", self.validate_audience_tag_enum()),
            ("Statistical Consistency", self.validate_statistical_consistency()),
            ("Date Range", self.validate_date_range()),
            ("Hierarchy State", self.validate_hierarchy_state_consistency()),
            ("Time Order", self.validate_time_order()),
        ]

        # Summary
        logger.info("\n" + "=" * 60)
        logger.info("VALIDATION SUMMARY")
        logger.info("=" * 60)

        total_records = 0
        total_errors = 0
        for name, (t, e) in results:
            total_records += t
            total_errors += e
            status = "✓ PASS" if e == 0 else f"✗ {e} ERRORS"
            logger.info(f"{name:25} : {status} ({t} checked)")

        logger.info("=" * 60)
        if total_errors == 0:
            logger.info("✅ ALL CHECKS PASSED!")
        else:
            logger.info(f"❌ {total_errors} ERRORS found in {total_records} checked records")
        logger.info("=" * 60)

        return total_errors


if __name__ == "__main__":
    validator = Validator()
    errors = validator.run_all_validations()
    exit(errors)
