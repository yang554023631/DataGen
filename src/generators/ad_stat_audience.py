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

        # For each audience type, split the total and generate records
        for audience_type in [AudienceType.GENDER, AudienceType.AGE, AudienceType.OS, AudienceType.INTEREST]:
            tags = AUDIENCE_TAG_VALUES[audience_type]
            num_tags = len(tags)
            # Split total to tags
            values = split_total(total_value, num_tags)

            # Generate a record per tag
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
