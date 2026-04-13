"""
广告活动生成器
- 每个广告主生成 5~15 个随机
- campaign_id 全局唯一
- 每个campaign包含 advertiser_id 和 advertiser_status 冗余字段
- 大部分状态为投放中(1)，每种其他状态各保留少量实例
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

from constants import (
    CampaignStatus,
    AdvertiserStatus,
    IS_DELETED,
    CAMPAIGN_MIN_PER_ADVERTISER,
    CAMPAIGN_MAX_PER_ADVERTISER
)
from utils.random_name import generate_random_name


class CampaignGenerator:
    def __init__(self, advertisers: List[Dict[str, Any]]):
        self.advertisers = advertisers
        self.next_id = 1

    def generate_one_for_advertiser(self, advertiser: Dict[str, Any]) -> Dict[str, Any]:
        """为给定广告主生成一个广告活动"""
        now = datetime.now()

        # 状态继承：如果广告主状态异常，campaign也需要对应异常
        adv_status = advertiser['status']
        if adv_status == AdvertiserStatus.PUNISHED:
            status = CampaignStatus.ABNORMAL
        elif adv_status == AdvertiserStatus.ARREARS:
            status = CampaignStatus.ARREARS
        else:
            # 正常广告主：大部分投放中，少量其他状态
            weights = [0.1, 0.7, 0.05, 0.05, 0.1]
            statuses = [
                CampaignStatus.DRAFT,
                CampaignStatus.RUNNING,
                CampaignStatus.ENDED,
                CampaignStatus.ARREARS,
                CampaignStatus.ABNORMAL
            ]
            status = random.choices(statuses, weights=weights)[0]

        # created_at 在最近一年内随机，晚于广告主创建时间
        adv_created_at = datetime.fromisoformat(advertiser['created_at'])
        now = datetime.now()
        days_diff = (now - adv_created_at).days
        if days_diff <= 0:
            days_after_adv = 0
        else:
            days_after_adv = random.randint(1 if days_diff > 1 else 0, days_diff)
        created_at = adv_created_at + timedelta(days=days_after_adv)
        updated_at = created_at + timedelta(hours=random.randint(1, 24 * 30))

        return {
            "campaign_id": self.next_id,
            "campaign_name": generate_random_name(),
            "advertiser_id": advertiser['advertiser_id'],
            "advertiser_status": adv_status,
            "status": status,
            "is_deleted": IS_DELETED,
            "created_at": created_at.isoformat(),
            "updated_at": updated_at.isoformat()
        }

    def generate_all(self) -> List[Dict[str, Any]]:
        """生成所有广告活动"""
        campaigns: List[Dict[str, Any]] = []

        for advertiser in self.advertisers:
            num_campaigns = random.randint(CAMPAIGN_MIN_PER_ADVERTISER, CAMPAIGN_MAX_PER_ADVERTISER)
            for _ in range(num_campaigns):
                campaign = self.generate_one_for_advertiser(advertiser)
                campaigns.append(campaign)
                self.next_id += 1

        return campaigns
