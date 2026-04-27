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
    REACH = 5           # 覆盖人数
    FREQUENCY = 6       # 频次

# 广告主行业枚举
class Industry:
    E_COMMERCE_RETAIL = "E-commerce & Retail"                 # 电商零售
    APPAREL_FASHION = "Apparel & Fashion"                     # 服装服饰
    BEAUTY_PERSONAL_CARE = "Beauty & Personal Care"           # 美妆个护
    FOOD_BEVERAGE = "Food & Beverage"                         # 食品饮料
    RESTAURANT_FOOD_SERVICE = "Restaurant & Food Service"     # 餐饮服务
    TRAVEL_HOSPITALITY = "Travel & Hospitality"               # 旅游酒店
    AIRLINES_TRANSPORTATION = "Airlines & Transportation"     # 航空出行
    FINANCIAL_SERVICES = "Financial Services"                 # 金融服务
    INSURANCE = "Insurance"                                   # 保险
    REAL_ESTATE = "Real Estate"                               # 房地产
    AUTOMOTIVE = "Automotive"                                 # 汽车制造
    EDUCATION_TRAINING = "Education & Training"               # 教育培训
    HEALTHCARE_MEDICAL = "Healthcare & Medical"               # 医疗健康
    PHARMACEUTICAL_BIOTECH = "Pharmaceutical & Biotech"       # 制药生物
    FITNESS_SPORTS = "Fitness & Sports"                       # 健身运动
    CONSUMER_ELECTRONICS = "Consumer Electronics"             # 电子产品
    SOFTWARE_SAAS = "Software & SaaS"                         # 软件服务/SaaS
    GAMING = "Gaming"                                         # 游戏
    ENTERTAINMENT_MEDIA = "Entertainment & Media"             # 娱乐媒体
    SOCIAL_MEDIA_APPS = "Social Media Apps"                   # 社交应用
    HOME_FURNITURE = "Home & Furniture"                       # 家居家具
    BABY_MATERNITY = "Baby & Maternity"                       # 母婴亲子
    PET_SUPPLIES = "Pet Supplies"                             # 宠物用品
    LUXURY_GOODS = "Luxury Goods"                             # 奢侈品
    JEWELRY_WATCHES = "Jewelry & Watches"                     # 珠宝手表
    INDUSTRIAL_MANUFACTURING = "Industrial Manufacturing"     # 工业制造
    ENERGY_ENVIRONMENT = "Energy & Environment"               # 能源环保
    LEGAL_SERVICES = "Legal Services"                         # 法律服务
    RECRUITMENT_HR = "Recruitment & HR"                       # 招聘猎头
    NON_PROFIT_CHARITY = "Non-profit & Charity"               # 非营利组织/公益

# 所有行业列表
INDUSTRY_LIST = [
    Industry.E_COMMERCE_RETAIL,
    Industry.APPAREL_FASHION,
    Industry.BEAUTY_PERSONAL_CARE,
    Industry.FOOD_BEVERAGE,
    Industry.RESTAURANT_FOOD_SERVICE,
    Industry.TRAVEL_HOSPITALITY,
    Industry.AIRLINES_TRANSPORTATION,
    Industry.FINANCIAL_SERVICES,
    Industry.INSURANCE,
    Industry.REAL_ESTATE,
    Industry.AUTOMOTIVE,
    Industry.EDUCATION_TRAINING,
    Industry.HEALTHCARE_MEDICAL,
    Industry.PHARMACEUTICAL_BIOTECH,
    Industry.FITNESS_SPORTS,
    Industry.CONSUMER_ELECTRONICS,
    Industry.SOFTWARE_SAAS,
    Industry.GAMING,
    Industry.ENTERTAINMENT_MEDIA,
    Industry.SOCIAL_MEDIA_APPS,
    Industry.HOME_FURNITURE,
    Industry.BABY_MATERNITY,
    Industry.PET_SUPPLIES,
    Industry.LUXURY_GOODS,
    Industry.JEWELRY_WATCHES,
    Industry.INDUSTRIAL_MANUFACTURING,
    Industry.ENERGY_ENVIRONMENT,
    Industry.LEGAL_SERVICES,
    Industry.RECRUITMENT_HR,
    Industry.NON_PROFIT_CHARITY,
]

# 受众类型
class AudienceType:
    GENDER = 1              # 性别
    AGE = 2                 # 年龄
    OS = 3                  # 手机操作系统
    INTEREST = 4            # 兴趣爱好
    OS_VERSION = 5          # 操作系统版本
    COUNTRY = 6             # 国家
    CITY = 7                # 城市

# 受众标签值 - 按受众类型分组
AUDIENCE_TAG_VALUES = {
    AudienceType.GENDER: [1, 2],                    # 1=男, 2=女
    AudienceType.AGE: [1, 2, 3, 4, 5, 6, 7, 8],     # 年龄分段
    AudienceType.OS: [1, 2, 3],                     # 1=iOS, 2=Android, 3=其他
    AudienceType.INTEREST: [1, 2, 3, 4, 5],         # 1=服装, 2=游戏, 3=旅游, 4=汽车, 5=学习
    AudienceType.OS_VERSION: [11, 12, 13, 21, 22, 23, 24, 25],  # 1x=iOS, 2x=Android
    AudienceType.COUNTRY: [101, 102, 103, 104, 105],  # 1xx=国家
    AudienceType.CITY: [
        2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010,  # 中国TOP10城市
        2011, 2012, 2013, 2014, 2015,                                    # 中国5个
        3001, 3002, 3003, 3004, 3005,                                   # 美国TOP5城市
    ],
}

AUDIENCE_TAG_LABELS = {
    AudienceType.GENDER: {1: "男", 2: "女"},
    AudienceType.AGE: {
        1: "0-9", 2: "10-19", 3: "20-29", 4: "30-39",
        5: "40-49", 6: "50-59", 7: "60-69", 8: "70+"
    },
    AudienceType.OS: {1: "iOS", 2: "Android", 3: "其他"},
    AudienceType.OS_VERSION: {
        11: "iOS 15", 12: "iOS 16", 13: "iOS 17",
        21: "Android 10", 22: "Android 11", 23: "Android 12",
        24: "Android 13", 25: "Android 14",
    },
    AudienceType.COUNTRY: {
        101: "中国", 102: "美国", 103: "日本", 104: "德国", 105: "英国",
    },
    AudienceType.CITY: {
        2001: "北京", 2002: "上海", 2003: "广州", 2004: "深圳", 2005: "杭州",
        2006: "成都", 2007: "重庆", 2008: "武汉", 2009: "西安", 2010: "南京",
        2011: "苏州", 2012: "郑州", 2013: "长沙", 2014: "青岛", 2015: "大连",
        3001: "纽约", 3002: "洛杉矶", 3003: "旧金山", 3004: "芝加哥", 3005: "休斯顿",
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
