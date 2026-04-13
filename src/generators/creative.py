"""
创意生成器
- 每个广告组生成 1~3 个随机
- creative_id 全局唯一
- 冗余 advertiser_id, advertiser_status, campaign_id, campaign_name, ad_group_id, ad_group_name
- 大部分状态为投放中(1)，其他状态各保留少量实例
- 继承上层状态
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

from constants import (
    CreativeStatus,
    AdGroupStatus,
    CampaignStatus,
    AdvertiserStatus,
    IS_DELETED,
    CREATIVE_MIN_PER_ADGROUP,
    CREATIVE_MAX_PER_ADGROUP
)
from utils.random_name import generate_random_name


class CreativeGenerator:
    def __init__(self, adgroups: List[Dict[str, Any]]):
        self.adgroups = adgroups
        self.next_id = 1

    def determine_status(self, adgroup: Dict[str, Any]) -> int:
        """根据上层状态确定创意状态"""
        adv_status = adgroup['advertiser_status']
        camp_status = adgroup['status']

        # 上层异常状态传递
        if adv_status != AdvertiserStatus.NORMAL:
            return CreativeStatus.PAUSED
        if camp_status == AdGroupStatus.REJECTED:
            return CreativeStatus.REJECTED
        elif camp_status == AdGroupStatus.ENDED:
            return CreativeStatus.ENDED
        elif camp_status == AdGroupStatus.PAUSED:
            return CreativeStatus.PAUSED
        elif camp_status == AdGroupStatus.DRAFT:
            return CreativeStatus.DRAFT

        # 上层正常，按概率分配
        weights = [0.05, 0.8, 0.05, 0.05, 0.05]
        statuses = [
            CreativeStatus.DRAFT,
            CreativeStatus.RUNNING,
            CreativeStatus.REJECTED,
            CreativeStatus.ENDED,
            CreativeStatus.PAUSED
        ]
        return random.choices(statuses, weights=weights)[0]

    def generate_one_for_adgroup(self, adgroup: Dict[str, Any]) -> Dict[str, Any]:
        """为给定广告组生成一个创意"""
        status = self.determine_status(adgroup)

        adgroup_created = datetime.fromisoformat(adgroup['created_at'])
        now = datetime.now()
        days_after_adgroup = random.randint(0, (now - adgroup_created).days)
        created_at = adgroup_created + timedelta(days=days_after_adgroup)
        updated_at = created_at + timedelta(hours=random.randint(1, 24 * 3))

        return {
            "creative_id": self.next_id,
            "creative_name": generate_random_name(),
            "advertiser_id": adgroup['advertiser_id'],
            "advertiser_status": adgroup['advertiser_status'],
            "campaign_id": adgroup['campaign_id'],
            "campaign_name": adgroup['campaign_name'],
            "ad_group_id": adgroup['ad_group_id'],
            "ad_group_name": adgroup['ad_group_name'],
            "status": status,
            "is_deleted": IS_DELETED,
            "created_at": created_at.isoformat(),
            "updated_at": updated_at.isoformat()
        }

    def generate_all(self) -> List[Dict[str, Any]]:
        """生成所有创意"""
        creatives: List[Dict[str, Any]] = []

        for adgroup in self.adgroups:
            num_creatives = random.randint(CREATIVE_MIN_PER_ADGROUP, CREATIVE_MAX_PER_ADGROUP)
            for _ in range(num_creatives):
                creative = self.generate_one_for_adgroup(adgroup)
                creatives.append(creative)
                self.next_id += 1

        return creatives
