"""
随机名称生成器：混合中文、数字、英文、下划线
"""
import random
from typing import List

# 常用中文词库，用于生成随机名称
CHINESE_WORDS = [
    "品牌", "推广", "营销", "活动", "新品", "节日", "促销", "爆款",
    "热门", "精选", "优惠", "限时", "专场", "新品", "旗舰", "官方",
    "直播", "短视频", "电商", "社交", "内容", "粉丝", "会员", "尊享",
    "春季", "夏季", "秋季", "冬季", "新年", "圣诞", "双十一", "六一八",
    "数码", "服装", "食品", "家居", "美妆", "母婴", "运动", "户外",
    "科技", "智能", "创新", "未来", "卓越", "品质", "尊享", "轻奢"
]

# 英文前缀词库
ENGLISH_WORDS = [
    "brand", "camp", "promo", "sale", "new", "hot", "top", "best",
    "premium", "elite", "pro", "max", "mini", "plus", "ultra", "smart",
    "spring", "summer", "autumn", "winter", "holiday", "festival",
    "digital", "fashion", "food", "home", "beauty", "baby", "sport"
]


def generate_random_name() -> str:
    """
    生成混合中文、数字、英文、下划线的随机名称
    格式示例：
    - 品牌促销_89_ab12
    - new_爆款_45
    - 限时秒杀_x99
    """
    parts: List[str] = []

    # 随机决定开头是中文还是英文
    if random.random() < 0.6:
        # 中文开头
        parts.append(random.choice(CHINESE_WORDS))
        if random.random() < 0.5:
            parts.append(random.choice(CHINESE_WORDS))
    else:
        # 英文开头
        parts.append(random.choice(ENGLISH_WORDS))

    # 添加下划线分隔
    if random.random() < 0.8:
        parts.append("_")

    # 添加数字
    if random.random() < 0.9:
        num_digits = random.randint(1, 3)
        number = ''.join(random.choices("0123456789", k=num_digits))
        parts.append(number)

    # 随机添加英文后缀
    if random.random() < 0.4:
        parts.append("_")
        if random.random() < 0.5:
            parts.append(random.choice(ENGLISH_WORDS))
        else:
            letters = ''.join(random.choices("abcdefghijklmnopqrstuvwxyz", k=random.randint(1, 3)))
            digits = ''.join(random.choices("0123456789", k=random.randint(1, 2)))
            parts.append(f"{letters}{digits}")

    # 清理连续下划线
    result = ''.join(parts)
    while "__" in result:
        result = result.replace("__", "_")
    result = result.strip("_")

    # 保证名称不为空
    if not result:
        result = f"ad_{random.randint(100, 999)}"

    return result
