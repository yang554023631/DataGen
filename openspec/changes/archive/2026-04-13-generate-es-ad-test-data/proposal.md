## Why

自定义广告报表项目需要符合真实业务结构的测试数据来进行开发和功能、性能测试。当前 Elasticsearch 中只有索引结构（mapping）没有数据，无法开展报表开发测试工作。本项目用于生成满足业务规则和一致性要求的测试数据。

## What Changes

- 创建基于 Python 的 Elasticsearch 广告测试数据生成工具
- 为 6 个广告相关索引生成测试数据：
  - 4 张维度表：advertiser、campaign、adgroup、creative
  - 2 张事实表：ad_stat_data（整体统计）、ad_stat_audience（受众细分统计）
- 生成的数据满足：
  - 层级结构一致性（低层级关联高层级ID正确）
  - 状态一致性（上层异常状态会传递到下层）
  - 时间一致性（投后数据在广告组投放时间段内）
  - 统计一致性（受众细分数据之和等于整体统计数据）
- 生成完成后直接批量写入本地 Elasticsearch

## Capabilities

### New Capabilities
- `ad-test-data-generator`: 根据预定义的业务规则和枚举值，生成广告维度和统计测试数据并写入 Elasticsearch

### Modified Capabilities
（无，这是全新项目）

## Impact

- 新建 Python 项目代码，这是全新项目，不影响现有代码
- 需要依赖 Elasticsearch Python 客户端库
- 输出直接写入本地 Elasticsearch 集群
