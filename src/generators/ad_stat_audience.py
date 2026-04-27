"""
ad_stat_audience 受众细分统计数据生成器
- 在 ad_stat_data 基础上，按 4 种受众类型拆分分别生成记录
- 每个 ad_stat_data 记录都必须有对应的受众细分数据
- audience_type 和 audience_tag_value 遵循联动枚举规则
- 每个 audience_type 下各 tag 的 data_value 之和等于 ad_stat_data 的 data_value
"""
import random
from typing import List, Dict, Any, Iterator

from constants import (
    AudienceType,
    AUDIENCE_TAG_VALUES,
    DataType,
    IS_DELETED
)


def split_total(total: int, num_tags: int) -> List[int]:
    """
    将总数拆分为 num_tags 个正整数，保证总和等于总数，每个至少为 1
    使用比例缩放法保证总和正确
    """
    if num_tags == 0:
        return []
    if num_tags == 1:
        return [total]

    # 给每个tag分配一个随机基数
    base = [random.randint(1, 100) for _ in range(num_tags)]
    total_base = sum(base)

    # 按比例缩放，保证总和为 total
    result = []
    running_sum = 0
    for i in range(num_tags):
        if i < num_tags - 1:
            # 计算比例值，至少为 1
            val = int(round(base[i] * total / total_base))
            val = max(val, 1)
            result.append(val)
            running_sum += val
        else:
            # 最后一个值保证总和正好是 total
            last_val = total - running_sum
            # 如果最后一个小于1，从前面调整
            if last_val < 1:
                # 需要增加多少给最后一个
                needed = 1 - last_val
                for j in range(len(result)):
                    if result[j] > 1:
                        take_away = min(needed, result[j] - 1)
                        result[j] -= take_away
                        needed -= take_away
                        if needed == 0:
                            break
                last_val = total - sum(result)
            result.append(last_val)

    return result


class AdStatAudienceGenerator:
    def __init__(self, ad_stat_data: List[Dict[str, Any]]):
        self.ad_stat_data = ad_stat_data

    def get_random_tag_values_for_types(self) -> Dict[int, List[int]]:
        """
        为每个受众类型随机选择 tag_values 的子集（实际会生成所有tag？不，根据需求，对于给定的ad_stat_data，每个audience_type要拆分每个tag_value都生成一条记录吗？
        需求说："对于每种 audience_type，将总数随机拆分给各个 audience_tag_value"
        所以每个 audience_type 下，每个 tag_value 都会有一条记录，总数拆分到每个tag
        """
        result: Dict[int, List[int]] = {}
        for audience_type in [AudienceType.GENDER, AudienceType.AGE, AudienceType.OS, AudienceType.INTEREST]:
            tags = AUDIENCE_TAG_VALUES[audience_type].copy()
            random.shuffle(tags)
            result[audience_type] = tags
        return result

    def generate_for_stat_record(self, stat_record: Dict[str, Any]) -> List[Dict[str, Any]]:
        """为给定的ad_stat_data记录生成所有受众细分记录"""
        result: List[Dict[str, Any]] = []
        total_value = stat_record['data_value']

        def generate_records(audience_type: int, tags: List[int], values: List[int]) -> None:
            """Generate records for a given audience type"""
            for tag, value in zip(tags, values):
                result.append({
                    "advertiser_id": stat_record['advertiser_id'],
                    "advertiser_status": stat_record['advertiser_status'],
                    "campaign_id": stat_record['campaign_id'],
                    "ad_group_id": stat_record['ad_group_id'],
                    "creative_id": stat_record['creative_id'],
                    "data_date": stat_record['data_date'],
                    "data_hour": stat_record['data_hour'],
                    "data_type": stat_record['data_type'],
                    "audience_type": audience_type,
                    "audience_tag_value": tag,
                    "data_value": value,
                    "is_deleted": IS_DELETED
                })

        # 1. Generate independent audience types (GENDER, AGE, INTEREST)
        for audience_type in [AudienceType.GENDER, AudienceType.AGE, AudienceType.INTEREST]:
            tags = AUDIENCE_TAG_VALUES[audience_type]
            values = split_total(total_value, len(tags))
            generate_records(audience_type, tags, values)

        # 2. Generate OS and OS_VERSION (linked)
        os_tags = AUDIENCE_TAG_VALUES[AudienceType.OS]
        os_values = split_total(total_value, len(os_tags))
        generate_records(AudienceType.OS, os_tags, os_values)

        # Map OS values to tag values: os_value_map[tag] = value
        os_value_map = dict(zip(os_tags, os_values))

        # Split iOS versions (tags start with 1: 11, 12, 13)
        ios_tags = [t for t in AUDIENCE_TAG_VALUES[AudienceType.OS_VERSION] if str(t).startswith('1')]
        ios_total = os_value_map.get(1, 0)
        if ios_total > 0:
            ios_values = split_total(ios_total, len(ios_tags))
            generate_records(AudienceType.OS_VERSION, ios_tags, ios_values)

        # Split Android versions (tags start with 2: 21, 22, 23, 24, 25)
        android_tags = [t for t in AUDIENCE_TAG_VALUES[AudienceType.OS_VERSION] if str(t).startswith('2')]
        android_total = os_value_map.get(2, 0)
        if android_total > 0:
            android_values = split_total(android_total, len(android_tags))
            generate_records(AudienceType.OS_VERSION, android_tags, android_values)

        # 3. Generate COUNTRY and CITY (linked)
        country_tags = AUDIENCE_TAG_VALUES[AudienceType.COUNTRY]
        country_values = split_total(total_value, len(country_tags))
        generate_records(AudienceType.COUNTRY, country_tags, country_values)

        # Map country values to tag values
        country_value_map = dict(zip(country_tags, country_values))

        # Split China cities (tags start with 2: 2001-2015)
        china_tags = [t for t in AUDIENCE_TAG_VALUES[AudienceType.CITY] if str(t).startswith('2')]
        china_total = country_value_map.get(101, 0)
        if china_total > 0:
            china_values = split_total(china_total, len(china_tags))
            generate_records(AudienceType.CITY, china_tags, china_values)

        # Split US cities (tags start with 3: 3001-3005)
        us_tags = [t for t in AUDIENCE_TAG_VALUES[AudienceType.CITY] if str(t).startswith('3')]
        us_total = country_value_map.get(102, 0)
        if us_total > 0:
            us_values = split_total(us_total, len(us_tags))
            generate_records(AudienceType.CITY, us_tags, us_values)

        return result

    def generate_batch(self, batch_size: int = 1000) -> Iterator[List[Dict[str, Any]]]:
        """以批次方式生成，避免内存占用过大"""
        batch: List[Dict[str, Any]] = []
        for stat_record in self.ad_stat_data:
            audience_records = self.generate_for_stat_record(stat_record)
            batch.extend(audience_records)
            if len(batch) >= batch_size:
                yield batch
                batch = []
        if batch:
            yield batch
