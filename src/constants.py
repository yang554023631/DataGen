"""
所有常量定义：枚举值、数据量级配置、ES索引名称
"""

# ====================
# 枚举值定义
# ====================

# 广告主状态
class AdvertiserStatus:
    NORMAL = 1          # 正常
    PUNISHED = 2        # 被惩罚
    ARREARS = 3         # 欠费

# 广告活动状态
class CampaignStatus:
    DRAFT = 0           # 新建
    RUNNING = 1         # 投放中
    ENDED = 2           # 已结束
    ARREARS = 3         # 欠费
    ABNORMAL = 4        # 异常

# 广告组状态
class AdGroupStatus:
    DRAFT = 0           # 草稿
    RUNNING = 1         # 投放中
    REJECTED = 3        # 拒审
    ENDED = 4           # 已结束
    PAUSED = 5          # 暂停

# 创意状态
class CreativeStatus:
    DRAFT = 0           # 草稿
    RUNNING = 1         # 投放中
    REJECTED = 2        # 拒审
    ENDED = 3           # 已结束
    PAUSED = 4          # 暂停

# 数据类型
class DataType:
    IMPRESSION = 1      # 曝光
    CLICK = 2           # 点击
    COST = 3            # 消费
    CONVERSION = 4      # 转化

# 受众类型
class AudienceType:
    GENDER = 1              # 性别
    AGE = 2                 # 年龄
    OS = 3                  # 手机操作系统
    INTEREST = 4            # 兴趣爱好

# 受众标签值 - 按受众类型分组
AUDIENCE_TAG_VALUES = {
    AudienceType.GENDER: [1, 2],                    # 1=男, 2=女
    AudienceType.AGE: [1, 2, 3, 4, 5, 6, 7, 8],     # 年龄分段
    AudienceType.OS: [1, 2, 3],                     # 1=iOS, 2=Android, 3=其他
    AudienceType.INTEREST: [1, 2, 3, 4, 5],         # 1=服装, 2=游戏, 3=旅游, 4=汽车, 5=学习
}

AUDIENCE_TAG_LABELS = {
    AudienceType.GENDER: {1: "男", 2: "女"},
    AudienceType.AGE: {
        1: "0-9", 2: "10-19", 3: "20-29", 4: "30-39",
        5: "40-49", 6: "50-59", 7: "60-69", 8: "70+"
    },
    AudienceType.OS: {1: "iOS", 2: "Android", 3: "其他"},
    AudienceType.INTEREST: {
        1: "服装", 2: "游戏", 3: "旅游", 4: "汽车", 5: "学习"
    },
}

# ====================
# 数据量级配置
# ====================

# 广告主数量
ADVERTISER_COUNT = 10
# 每个广告主的最少/最多campaign
CAMPAIGN_MIN_PER_ADVERTISER = 5
CAMPAIGN_MAX_PER_ADVERTISER = 15
# 每个campaign的最少/最多adgroup
ADGROUP_MIN_PER_CAMPAIGN = 1
ADGROUP_MAX_PER_CAMPAIGN = 5
# 每个adgroup的最少/最多creative
CREATIVE_MIN_PER_ADGROUP = 1
CREATIVE_MAX_PER_ADGROUP = 3

# 数据值范围
DATA_VALUE_MIN = {
    DataType.IMPRESSION: 100,
    DataType.CLICK: 10,
    DataType.COST: 1,
    DataType.CONVERSION: 1,
}
DATA_VALUE_MAX = {
    DataType.IMPRESSION: 100000,
    DataType.CLICK: 10000,
    DataType.COST: 100,
    DataType.CONVERSION: 1000,
}

# 日期范围：最近365天
DATE_RANGE_DAYS = 365
# adgroup投放时长范围（天）
ADGROUP_DURATION_MIN_DAYS = 7
ADGROUP_DURATION_MAX_DAYS = 90

# 有数据的天数概率：大约一半天数有数据
DATA_EXIST_PROBABILITY = 0.5

# ====================
# Elasticsearch配置
# ====================

ES_HOST = "http://localhost:9200"
ES_USERNAME = "elastic"
ES_PASSWORD = "changeme"

# 索引名称
INDICES = {
    "advertiser": "advertiser",
    "campaign": "campaign",
    "adgroup": "adgroup",
    "creative": "creative",
    "ad_stat_data": "ad_stat_data",
    "ad_stat_audience": "ad_stat_audience",
}

# 批量写入大小
BATCH_SIZE = 1000

# 固定is_deleted=0
IS_DELETED = 0
