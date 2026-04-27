"""
广告主生成器
根据规格：
- 总共生成 10 个广告主
- 8 个正常(1)，1 个被惩罚(2)，1 个欠费(3)
- 所有 is_deleted = 0
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

from constants import (
    AdvertiserStatus,
    IS_DELETED,
    ADVERTISER_COUNT,
    INDUSTRY_LIST
)
from utils.random_name import generate_random_name


class AdvertiserGenerator:
    def __init__(self):
        self.next_id = 1

    def generate_one(self, status: int) -> Dict[str, Any]:
        """生成单个广告主"""
        now = datetime.now()
        # created_at 在最近一年内随机
        days_ago = random.randint(0, 365)
        created_at = now - timedelta(days=days_ago)
        # updated_at >= created_at
        updated_at = created_at + timedelta(hours=random.randint(1, days_ago * 24))

        return {
            "advertiser_id": self.next_id,
            "advertiser_name": generate_random_name(),
            "status": status,
            "industry": random.choice(INDUSTRY_LIST),
            "is_deleted": IS_DELETED,
            "created_at": created_at.isoformat(),
            "updated_at": updated_at.isoformat()
        }

    def generate_all(self) -> List[Dict[str, Any]]:
        """生成所有广告主，保证正确状态分布"""
        advertisers: List[Dict[str, Any]] = []

        # 8 normal
        for _ in range(8):
            adv = self.generate_one(AdvertiserStatus.NORMAL)
            advertisers.append(adv)
            self.next_id += 1

        # 1 punished
        adv = self.generate_one(AdvertiserStatus.PUNISHED)
        advertisers.append(adv)
        self.next_id += 1

        # 1 arrears
        adv = self.generate_one(AdvertiserStatus.ARREARS)
        advertisers.append(adv)
        self.next_id += 1

        # 打乱顺序
        random.shuffle(advertisers)

        return advertisers
