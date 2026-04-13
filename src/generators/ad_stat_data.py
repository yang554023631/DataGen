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
                            # For each hour, three data types
                            for data_type in [DataType.IMPRESSION, DataType.CLICK, DataType.COST]:
                                value = random.randint(
                                    DATA_VALUE_MIN[data_type],
                                    DATA_VALUE_MAX[data_type]
                                )
                                result.append({
                                    "advertiser_id": creative['advertiser_id'],
                                    "advertiser_status": creative['advertiser_status'],
                                    "campaign_id": creative['campaign_id'],
                                    "ad_group_id": creative['ad_group_id'],
                                    "creative_id": creative['creative_id'],
                                    "data_date": date.isoformat(),
                                    "data_hour": hour,
                                    "data_type": data_type,
                                    "data_value": value,
                                    "is_deleted": IS_DELETED
                                })
                date += timedelta(days=1)

        return result
