## Why

原数据生成器只包含曝光、点击、消费三种数据类型，缺少转化（conversion）数据类型。同时原生成逻辑每种数据类型都一定会生成，导致点击和曝光记录数相同，不符合真实业务中 `曝光 > 点击 > 转化` 的数量分布规律。需要新增转化类型并添加数值和数量约束。

## What Changes

- 新增 data_type = 4 对应 conversion（转化）数据类型
- 修改 COST（消费）数据值范围为 1 ~ 100
- 调整生成逻辑，满足两层约束：
  - 记录数约束：曝光条数 ≥ 点击条数 ≥ 转化条数（点击率≈2%，转化率≈5%基于点击）
  - 数值大小约束：同一小时内 曝光值 > 点击值 > 转化值 严格成立
- 新增数据类型自动在 ad_stat_audience 受众细分表中生成对应记录，无需额外修改

## Capabilities

### New Capabilities
（无新增能力，这是对现有能力的修改）

### Modified Capabilities
- `ad-test-data-generator`: 修改数据类型定义和数据生成规则，新增 conversion 类型，增加 `曝光 > 点击 > 转化` 约束

## Impact

- 修改 `src/constants.py` - 新增枚举，调整数据范围
- 修改 `src/generators/ad_stat_data.py` - 调整生成逻辑实现约束
- `ad_stat_audience` 自动兼容，无需修改
- `validate.py` 验证逻辑不依赖具体 data_type，无需修改
