## MODIFIED Requirements

### Requirement: Generate 2 fact tables for statistical data
系统 SHALL 生成 2 张投后统计事实表，统计粒度为 **创意 + 日期 + 小时**。支持四种数据类型：曝光(1)、点击(2)、消费(3)、转化(4)。

#### Scenario: Generate ad_stat_data
- **WHEN** 生成整体统计数据
- **THEN** 只对投放时间段内（日期在 `adgroup.start_time` 和 `adgroup.end_time` 之间）且正在投放的创意生成数据
- **AND** **每个** 正在投放的创意，在其投放时间段内 **大约一半的天数有数据**（随机，平均一半）
- **AND** **只要当天有数据，就必须包含** 曝光，点击按 2% 概率生成，转化只有点击生成后按 5% 概率生成，消费一定生成
- **AND** 每个有投放的 (creative + 日期 + 小时 + data_type) 生成一条记录
- **AND** `data_value` 满足：同一 (creative + 日期 + 小时) 内，`曝光值 > 点击值 > 转化值` 严格成立，各类型取值范围为：
  - 曝光: 100 ~ 100000
  - 点击: 10 ~ 10000，且 ≤ 曝光值 - 1
  - 消费: 1 ~ 100
  - 转化: 1 ~ 1000，且 ≤ 点击值 - 1

#### Scenario: Generate ad_stat_audience
- **WHEN** 生成受众细分统计数据
- **THEN** 在 `ad_stat_data` 基础上，按 4 种受众类型拆分分别生成记录
- **AND** **每个 ad_stat_data 记录都必须有对应的受众细分数据**（包括新增的 conversion 类型）
- **AND** `audience_type` 和 `audience_tag_value` 遵循联动枚举规则

### Requirement: Enforce data value ordering constraint
系统 SHALL 在单条小时粒度上满足数值大小约束：`曝光值 > 点击值 > 转化值`。

#### Scenario: Value ordering constraint enforced
- **WHEN** 曝光、点击、转化在同一 (creative + 日期 + 小时) 都存在
- **THEN** `impression_value > click_value > conversion_value` SHALL 严格成立

#### Scenario: Record count distribution matches real business
- **WHEN** 数据生成完成
- **THEN** 记录数分布 SHALL 满足 `曝光条数 ≥ 点击条数 ≥ 转化条数`
- **AND** 点击率大约在 2% 左右，转化率（基于点击）大约在 5% 左右

### Requirement: Maintain statistical consistency
系统 SHALL 保持 `ad_stat_data` 和 `ad_stat_audience` 的统计一致性：同一个 (creative + 日期 + 小时 + data_type)，每个 `audience_type` 下所有 `audience_tag_value` 的 `data_value` 之和 SHALL 等于 `ad_stat_data` 中的 `data_value`。该保证对新增的 conversion 类型同样生效。

#### Scenario: Sum of audience segments equals total for conversion
- **WHEN** 对给定 (creative, data_date, data_hour, conversion data_type) 计算总和
- **THEN** 对于每个 audience_type，所有 audience_tag_value 的 data_value 相加等于 ad_stat_data 中对应的 data_value

## ADDED Requirements

### Requirement: Add conversion data type enumeration
系统 SHALL 定义 `data_type = 4` 对应 conversion（转化）数据类型。

#### Scenario: Conversion data type defined
- **WHEN** 生成 ad_stat_data 记录
- **THEN** conversion 类型的 data_type SHALL 等于 4
- **AND** conversion 数据值范围 SHALL 在 [1, 1000] 之间

## MODIFIED Requirements (data_type value range changed)

### Requirement: Data type value ranges
各数据类型的数值随机范围 SHALL 符合：

| 数据类型 | MIN | MAX |
|---------|-----|-----|
| IMPRESSION (曝光) | 100 | 100000 |
| CLICK (点击) | 10 | 10000 |
| COST (消费) | 1 | 100 |
| CONVERSION (转化) | 1 | 1000 |
