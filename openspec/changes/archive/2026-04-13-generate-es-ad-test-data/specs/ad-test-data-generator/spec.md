## ADDED Requirements

### Requirement: Generate 4 dimension tables
系统 SHALL 生成 4 张广告维度表数据，层级关系从高到低为 advertiser → campaign → adgroup → creative。低层级 SHALL 冗余高层级的关键字段（ID、名称、状态）。

#### Scenario: Generate advertisers
- **WHEN** 生成广告主数据
- **THEN** 系统生成 10 个广告主
- **AND** 其中 8 个状态为正常(1)，1 个为被惩罚(2)，1 个为欠费(3)
- **AND** 所有广告主 `is_deleted = 0`
- **AND** `advertiser_name` 使用中文、数字、英文字母、下划线组合生成

#### Scenario: Generate campaigns
- **WHEN** 生成广告活动数据
- **THEN** 每个广告主生成 5 ~ 15 个广告活动（随机）
- **AND** `campaign_id` 全局唯一
- **AND** 每个campaign包含 `advertiser_id` 和 `advertiser_status` 冗余字段
- **AND** 大部分campaign状态为投放中(1)，每种其他状态（新建、结束、欠费、异常）各保留少量实例
- **AND** `campaign_name` 使用中文、数字、英文字母、下划线组合生成
- **AND** `is_deleted = 0`

#### Scenario: Generate adgroups
- **WHEN** 生成广告组数据
- **THEN** 每个广告活动生成 1 ~ 5 个广告组（随机）
- **AND** `ad_group_id` 全局唯一
- **AND** 每个广告组包含 `advertiser_id`, `advertiser_status`, `campaign_id`, `campaign_name` 冗余字段
- **AND** 每个广告主下有 1 ~ 2 个拒审(3)状态的广告组
- **AND** 大部分状态为投放中(1)，其他状态各保留少量实例
- **AND** 每个广告组有 `start_time`（投放开始时间）和 `end_time`（投放结束时间），且 `start_time < end_time`
- **AND** `ad_group_name` 使用中文、数字、英文字母、下划线组合生成
- **AND** `is_deleted = 0`

#### Scenario: Generate creatives
- **WHEN** 生成创意数据
- **THEN** 每个广告组生成 1 ~ 3 个创意（随机）
- **AND** `creative_id` 全局唯一
- **AND** 每个创意冗余 `advertiser_id`, `advertiser_status`, `campaign_id`, `campaign_name`, `ad_group_id`, `ad_group_name` 字段
- **AND** 大部分状态为投放中(1)，其他状态各保留少量实例
- **AND** `creative_name` 使用中文、数字、英文字母、下划线组合生成
- **AND** `is_deleted = 0`

### Requirement: Maintain hierarchy state consistency
系统 SHALL 保持层级状态一致性：上层实体状态异常时，下层实体状态也 SHALL 对应异常。

#### Scenario: Advertiser status propagates down
- **WHEN** 广告主状态为欠费或惩罚
- **THEN** 该广告主下所有 campaign, adgroup, creative 状态都 SHALL 为对应异常状态

#### Scenario: Campaign status propagates down
- **WHEN** 广告活动状态为异常
- **THEN** 该活动下所有 adgroup, creative 状态都 SHALL 为对应异常

### Requirement: Maintain time consistency on all entities
系统 SHALL 在所有实体上保持时间一致性。

#### Scenario: Dimension table time order
- **WHEN** 生成维度表的 `created_at` 和 `updated_at`
- **THEN** `created_at` SHALL 小于等于 `updated_at`

#### Scenario: Adgroup投放时间顺序
- **WHEN** 生成广告组的 `start_time` 和 `end_time`
- **THEN** `start_time` SHALL 小于 `end_time`
- **AND** `end_time - start_time` 的天数间隔 SHALL 在 7 ~ 90 天之间随机
- **AND** `start_time` 和 `end_time` 整个投放区间 SHALL 随机分布在最近 365 天范围内（从一年前到今天）

### Requirement: Generate 2 fact tables for statistical data
系统 SHALL 生成 2 张投后统计事实表，统计粒度为 **创意 + 日期 + 小时**。

#### Scenario: Generate ad_stat_data
- **WHEN** 生成整体统计数据
- **THEN** 只对投放时间段内（日期在 `adgroup.start_time` 和 `adgroup.end_time` 之间）且正在投放的创意生成数据
- **AND** **每个** 正在投放的创意，在其投放时间段内 **大约一半的天数有数据**（随机，平均一半）
- **AND** **只要当天有数据，就必须包含** data_type = 1(曝光)、2(点击)、3(消费) 三种数据
- **AND** 每个有投放的 (creative + 日期 + 小时 + data_type) 生成一条记录
- **AND** `data_value` 为合理范围内的随机整数

#### Scenario: Generate ad_stat_audience
- **WHEN** 生成受众细分统计数据
- **THEN** 在 `ad_stat_data` 基础上，按 4 种受众类型拆分分别生成记录
- **AND** **每个 ad_stat_data 记录都必须有对应的受众细分数据**
- **AND** `audience_type` 和 `audience_tag_value` 遵循联动枚举规则

### Requirement: Enforce audience tag value enumeration
系统 SHALL 严格遵循 `audience_type` 与 `audience_tag_value` 的联动枚举规则：

| audience_type | 类型 | audience_tag_value 枚举 |
|---------------|------|------------------------|
| 1 | 性别 | 1=男, 2=女 |
| 2 | 年龄 | 1=0-9, 2=10-19, 3=20-29, 4=30-39, 5=40-49, 6=50-59, 7=60-69, 8=70+ |
| 3 | 手机操作系统 | 1=iOS, 2=Android, 3=其他 |
| 4 | 兴趣爱好 | 1=服装, 2=游戏, 3=旅游, 4=汽车, 5=学习 |

#### Scenario: Validate audience tag pairing
- **WHEN** 生成 `ad_stat_audience` 记录
- **THEN** `audience_tag_value` SHALL 属于对应 `audience_type` 定义的枚举范围内

### Requirement: Maintain statistical consistency
系统 SHALL 保持 `ad_stat_data` 和 `ad_stat_audience` 的统计一致性：同一个 (creative + 日期 + 小时 + data_type)，每个 `audience_type` 下所有 `audience_tag_value` 的 `data_value` 之和 SHALL 等于 `ad_stat_data` 中的 `data_value`。

#### Scenario: Sum of audience segments equals total
- **WHEN** 对给定 (creative, data_date, data_hour, data_type) 计算总和
- **THEN** 对于每个 audience_type，所有 audience_tag_value 的 data_value 相加等于 ad_stat_data 中对应的 data_value

### Requirement: Maintain foreign key consistency
所有事实表的外键 SHALL 能在维度表中找到对应记录，不允许存在孤立的统计数据。

#### Scenario: Fact record references existing dimension
- **WHEN** 生成投后统计记录
- **THEN** `advertiser_id`, `campaign_id`, `ad_group_id`, `creative_id` 都 SHALL 存在于对应的维度表中

### Requirement: Maintain time consistency for fact data
投后统计数据的 `data_date` SHALL 在对应 `ad_group` 的 `start_time` 和 `end_time` 范围内。

#### Scenario: Fact date within adgroup投放 period
- **WHEN** 生成投后统计记录
- **THEN** `data_date` SHALL >= adgroup.start_time 的日期部分
- **AND** `data_date` SHALL <= adgroup.end_time 的日期部分

### Requirement: Generate 365 days of data
系统 SHALL 生成从一年前到今天共 365 天的投后统计数据。

#### Scenario: Correct date range
- **WHEN** 完成数据生成
- **THEN** 投后数据覆盖的日期范围是从（当前日期 - 365 天）到当前日期

### Requirement: Clear existing data before write
系统 SHALL 在生成新数据之前，先清空 6 个目标索引中的所有现有文档，**保留索引结构和 mapping 不改变**。这样工具可以重复运行，每次都得到干净完整的新数据。

#### Scenario: Clear existing documents
- **WHEN** 程序启动开始生成数据前
- **THEN** 系统删除 advertiser、campaign、adgroup、creative、ad_stat_data、ad_stat_audience 这 6 个索引中的所有文档
- **AND** 保留索引本身和 mapping 不变

### Requirement: Output to Elasticsearch
数据生成完成后，系统 SHALL 直接批量写入到本地 Elasticsearch 集群对应的索引中。

#### Scenario: Bulk write to ES
- **WHEN** 所有数据生成完成
- **THEN** 系统使用 bulk API 将数据写入到本地 Elasticsearch 的对应 6 个索引中
- **AND** 写入完成后打印写入统计信息

### Requirement: Data consistency validation script
系统 SHALL 提供一个独立的验证脚本，从 ES 中读取生成的数据，验证所有业务约束是否满足。

#### Scenario: Validate all consistency rules
- **WHEN** 运行验证脚本
- **THEN** 脚本验证以下约束：
  1. 所有事实表的外键都能在维度表找到对应记录
  2. ad_stat_audience 中 audience_type 和 audience_tag_value 匹配枚举规则
  3. 每个 (creative + date + hour + data_type)，各 audience_type 拆分总和等于 ad_stat_data 总数
  4. 所有 fact 数据的 data_date 在对应 adgroup 的 [start_time, end_time] 范围内
  5. 层级状态一致性：上层异常 → 下层异常
  6. 所有时间顺序：created_at ≤ updated_at，start_time < end_time
- **AND** 脚本输出验证结果，统计通过/失败的检查项
