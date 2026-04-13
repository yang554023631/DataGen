"""
广告组生成器
- 每个广告活动生成 1~5 个随机
- ad_group_id 全局唯一
- 冗余 advertiser_id, advertiser_status, campaign_id, campaign_name
- 每个广告主下有 1~2 个拒审(3)状态的广告组
- 大部分状态为投放中(1)，其他状态各保留少量实例
- 生成 start_time 和 end_time，间隔 7~90 天，分布在最近 365 天
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

from constants import (
    AdGroupStatus,
    CampaignStatus,
    AdvertiserStatus,
    IS_DELETED,
    ADGROUP_MIN_PER_CAMPAIGN,
    ADGROUP_MAX_PER_CAMPAIGN,
    ADGROUP_DURATION_MIN_DAYS,
    ADGROUP_DURATION_MAX_DAYS,
    DATE_RANGE_DAYS
)
from utils.random_name import generate_random_name


class AdGroupGenerator:
    def __init__(self, campaigns: List[Dict[str, Any]]):
        self.campaigns = campaigns
        self.next_id = 1
        # Track how many rejected adgroups per advertiser
        self.rejected_count_by_advertiser: Dict[int, int] = {}

    def determine_status(self, campaign: Dict[str, Any]) -> int:
        """根据上层状态确定当前广告组状态"""
        adv_status = campaign['advertiser_status']
        camp_status = campaign['status']

        # 上层异常状态，向下传递
        if adv_status != AdvertiserStatus.NORMAL:
            if adv_status == AdvertiserStatus.PUNISHED:
                return AdGroupStatus.PAUSED
            elif adv_status == AdvertiserStatus.ARREARS:
                return AdGroupStatus.PAUSED
        if camp_status == CampaignStatus.ABNORMAL:
            return AdGroupStatus.PAUSED
        elif camp_status == CampaignStatus.ENDED:
            return AdGroupStatus.ENDED
        elif camp_status == CampaignStatus.DRAFT:
            return AdGroupStatus.DRAFT
        elif camp_status == CampaignStatus.ARREARS:
            return AdGroupStatus.PAUSED

        # 上层正常，按概率分配状态，确保每个advertiser至少有1-2个拒审
        advertiser_id = campaign['advertiser_id']
        rejected_count = self.rejected_count_by_advertiser.get(advertiser_id, 0)

        # 如果这个广告主还没有拒审，强制生成一个
        if rejected_count < 1:
            self.rejected_count_by_advertiser[advertiser_id] = rejected_count + 1
            return AdGroupStatus.REJECTED

        # 权重分配
        weights = [0.05, 0.75, 0.05, 0.05, 0.10]
        statuses = [
            AdGroupStatus.DRAFT,
            AdGroupStatus.RUNNING,
            AdGroupStatus.REJECTED,
            AdGroupStatus.ENDED,
            AdGroupStatus.PAUSED
        ]
        status = random.choices(statuses, weights=weights)[0]

        if status == AdGroupStatus.REJECTED:
            self.rejected_count_by_advertiser[advertiser_id] = rejected_count + 1

        return status

    def generate_start_end_time(self) -> tuple[str, str]:
        """生成起止时间：
        - start_time < end_time
        - 间隔 7~90 天
        - 整个区间在最近 365 天内
        """
        now = datetime.now()
        # start_time 在过去 365 天内随机
        start_days_ago = random.randint(0, DATE_RANGE_DAYS - ADGROUP_DURATION_MIN_DAYS)
        start_time = now - timedelta(days=start_days_ago)
        # 时长 7~90 天
        duration = random.randint(ADGROUP_DURATION_MIN_DAYS, ADGROUP_DURATION_MAX_DAYS)
        end_time = start_time + timedelta(days=duration)

        return start_time.isoformat(), end_time.isoformat()

    def generate_one_for_campaign(self, campaign: Dict[str, Any]) -> Dict[str, Any]:
        """为给定campaign生成一个广告组"""
        status = self.determine_status(campaign)
        start_time, end_time = self.generate_start_end_time()

        now = datetime.now()
        campaign_created = datetime.fromisoformat(campaign['created_at'])
        # created_at 在 campaign 创建之后
        days_diff = (now - campaign_created).days
        if days_diff <= 0:
            days_after_campaign = 0
        else:
            days_after_campaign = random.randint(0 if days_diff == 1 else 1, days_diff)
        created_at = campaign_created + timedelta(days=days_after_campaign)
        updated_at = created_at + timedelta(hours=random.randint(1, 24 * 7))

        return {
            "ad_group_id": self.next_id,
            "ad_group_name": generate_random_name(),
            "advertiser_id": campaign['advertiser_id'],
            "advertiser_status": campaign['advertiser_status'],
            "campaign_id": campaign['campaign_id'],
            "campaign_name": campaign['campaign_name'],
            "status": status,
            "start_time": start_time,
            "end_time": end_time,
            "is_deleted": IS_DELETED,
            "created_at": created_at.isoformat(),
            "updated_at": updated_at.isoformat()
        }

    def generate_all(self) -> List[Dict[str, Any]]:
        """生成所有广告组"""
        adgroups: List[Dict[str, Any]] = []

        for campaign in self.campaigns:
            num_adgroups = random.randint(ADGROUP_MIN_PER_CAMPAIGN, ADGROUP_MAX_PER_CAMPAIGN)
            for _ in range(num_adgroups):
                adgroup = self.generate_one_for_campaign(campaign)
                adgroups.append(adgroup)
                self.next_id += 1

        return adgroups
