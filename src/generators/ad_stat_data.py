"""
ad_stat_data 整体统计数据生成器
- 只对投放时间段内（日期在 adgroup.start_time 和 adgroup.end_time 之间）且正在投放的创意生成数据
- 每个正在投放的创意，大约一半天数有数据（随机）
- 只要当天有数据，就必须包含 data_type = 1(曝光)、2(点击)、3(消费) 三种数据
- 每个 (creative + 日期 + 小时 + data_type) 生成一条记录
- data_value 为合理范围内随机整数
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple

from constants import (
    DataType,
    AdGroupStatus,
    CreativeStatus,
    DATA_VALUE_MIN,
    DATA_VALUE_MAX,
    DATA_EXIST_PROBABILITY,
    DATE_RANGE_DAYS,
    IS_DELETED
)


class AdStatDataGenerator:
    def __init__(self, creatives: List[Dict[str, Any]], adgroups: List[Dict[str, Any]]):
        self.creatives = creatives
        # Build adgroup lookup by ad_group_id
        self.adgroup_map: Dict[int, Dict[str, Any]] = {
            ag['ad_group_id']: ag for ag in adgroups
        }

    def generate_all(self) -> List[Dict[str, Any]]:
        """生成所有ad_stat_data记录"""
        result: List[Dict[str, Any]] = []
        now = datetime.now()
        start_date = now.date() - timedelta(days=DATE_RANGE_DAYS)

        # Iterate all creatives
        for creative in self.creatives:
            # Only generate if creative is running
            if creative['status'] != CreativeStatus.RUNNING:
                continue

            adgroup_id = creative['ad_group_id']
            adgroup = self.adgroup_map[adgroup_id]

            # Only generate if adgroup is running
            if adgroup['status'] != AdGroupStatus.RUNNING:
                continue

            # Get adgroup start and end date (date part only)
            ag_start = datetime.fromisoformat(adgroup['start_time']).date()
            ag_end = datetime.fromisoformat(adgroup['end_time']).date()

            # Clamp to our date range [start_date, now.date()]
            current_start = max(ag_start, start_date)
            current_end = min(ag_end, now.date())

            if current_start > current_end:
                continue

            # Iterate each date in this range
            date = current_start
            while date <= current_end:
                # 50% chance to have data on this date
                if random.random() < DATA_EXIST_PROBABILITY:
                    # Generate 24 hours, roughly 1/3 of hours have data (makes it more natural)
                    for hour in range(24):
                        if random.random() < 0.33:
                            # 1. Impression (exposure) - always generated
                            impression_val = random.randint(
                                DATA_VALUE_MIN[DataType.IMPRESSION],
                                DATA_VALUE_MAX[DataType.IMPRESSION]
                            )
                            result.append({
                                "advertiser_id": creative['advertiser_id'],
                                "advertiser_status": creative['advertiser_status'],
                                "campaign_id": creative['campaign_id'],
                                "ad_group_id": creative['ad_group_id'],
                                "creative_id": creative['creative_id'],
                                "data_date": date.isoformat(),
                                "data_hour": hour,
                                "data_type": DataType.IMPRESSION,
                                "data_value": impression_val,
                                "is_deleted": IS_DELETED
                            })

                            # 2. Click - calculate by CTR proportional to impressions
                            # CTR ranges from 0.5% to 4% (random uniform distribution)
                            ctr = random.uniform(0.005, 0.04)
                            click_val = int(impression_val * ctr)
                            if click_val < 1:
                                click_val = 1  # Guarantee at least one click
                            # Boundary check: click < impression
                            click_val = min(click_val, impression_val - 1)
                            result.append({
                                "advertiser_id": creative['advertiser_id'],
                                "advertiser_status": creative['advertiser_status'],
                                "campaign_id": creative['campaign_id'],
                                "ad_group_id": creative['ad_group_id'],
                                "creative_id": creative['creative_id'],
                                "data_date": date.isoformat(),
                                "data_hour": hour,
                                "data_type": DataType.CLICK,
                                "data_value": click_val,
                                "is_deleted": IS_DELETED
                            })

                            # 3. Conversion - calculate by CVR proportional to clicks
                            # CVR ranges from 1% to 5% (random uniform distribution)
                            cvr = random.uniform(0.01, 0.05)
                            conv_val = int(click_val * cvr)
                            if conv_val < 1:
                                conv_val = 1  # Guarantee at least one conversion
                            # Boundary check: conversion < click
                            conv_val = min(conv_val, click_val - 1)
                            result.append({
                                "advertiser_id": creative['advertiser_id'],
                                "advertiser_status": creative['advertiser_status'],
                                "campaign_id": creative['campaign_id'],
                                "ad_group_id": creative['ad_group_id'],
                                "creative_id": creative['creative_id'],
                                "data_date": date.isoformat(),
                                "data_hour": hour,
                                "data_type": DataType.CONVERSION,
                                "data_value": conv_val,
                                "is_deleted": IS_DELETED
                            })

                            # 4. Cost - always generated, independent
                            cost_val = random.randint(
                                DATA_VALUE_MIN[DataType.COST],
                                DATA_VALUE_MAX[DataType.COST]
                            )
                            result.append({
                                "advertiser_id": creative['advertiser_id'],
                                "advertiser_status": creative['advertiser_status'],
                                "campaign_id": creative['campaign_id'],
                                "ad_group_id": creative['ad_group_id'],
                                "creative_id": creative['creative_id'],
                                "data_date": date.isoformat(),
                                "data_hour": hour,
                                "data_type": DataType.COST,
                                "data_value": cost_val,
                                "is_deleted": IS_DELETED
                            })

                            # 5. Reach - unique users, calculated from impression and frequency
                            # Frequency typically ranges from 1.0 to 10.0
                            frequency = random.uniform(1.0, 10.0)
                            # Reach = Impression / Frequency (integer)
                            reach_val = max(1, int(impression_val / frequency))
                            result.append({
                                "advertiser_id": creative['advertiser_id'],
                                "advertiser_status": creative['advertiser_status'],
                                "campaign_id": creative['campaign_id'],
                                "ad_group_id": creative['ad_group_id'],
                                "creative_id": creative['creative_id'],
                                "data_date": date.isoformat(),
                                "data_hour": hour,
                                "data_type": DataType.REACH,
                                "data_value": reach_val,
                                "is_deleted": IS_DELETED
                            })

                            # 6. Frequency - average impressions per user
                            # Recalculate to ensure Impression ≈ Reach × Frequency within 5% margin
                            actual_frequency = impression_val / reach_val
                            # Store as integer by scaling (multiply by 100 to preserve 2 decimal places)
                            frequency_val = int(actual_frequency * 100)
                            result.append({
                                "advertiser_id": creative['advertiser_id'],
                                "advertiser_status": creative['advertiser_status'],
                                "campaign_id": creative['campaign_id'],
                                "ad_group_id": creative['ad_group_id'],
                                "creative_id": creative['creative_id'],
                                "data_date": date.isoformat(),
                                "data_hour": hour,
                                "data_type": DataType.FREQUENCY,
                                "data_value": frequency_val,
                                "is_deleted": IS_DELETED
                            })
                date += timedelta(days=1)

        return result
