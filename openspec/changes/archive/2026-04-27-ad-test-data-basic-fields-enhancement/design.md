## Context

当前项目是一个 Elasticsearch 广告测试数据生成器，包含以下核心模块：
- `constants.py`：枚举定义和配置常量
- `generators/`：各层级数据生成器（advertiser, campaign, adgroup, creative, ad_stat_data, ad_stat_audience）
- `utils/`：ES 客户端和工具函数

当前已有的受众维度：GENDER(1), AGE(2), OS(3), INTEREST(4)
当前已有的数据类型：IMPRESSION(1), CLICK(2), COST(3), CONVERSION(4)

## Goals / Non-Goals

**Goals:**
- 为广告主增加 `industry` 行业字段，支持 30 个行业枚举
- 新增 OS_VERSION 受众维度，与现有 OS 维度联动保证数据一致性
- 新增 COUNTRY 和 CITY 受众维度，两级联动保证一致性
- 新增 REACH 和 FREQUENCY 数据类型，保证 Impression ≈ Reach × Frequency
- 提供增量补全脚本，为 ES 中已有的广告主数据补充 industry 字段
- 所有改动向后兼容，不破坏现有数据结构和生成逻辑

**Non-Goals:**
- 不实现问题场景和亮点场景的可配置生成逻辑（留待后续 Proposal 2）
- 不改变现有 ES 索引的 mapping（新字段兼容现有动态 mapping）
- 不新增渠道字段和归因相关逻辑

## Decisions

### 1. 行业字段实现方案
- **Decision**：在 advertiser 生成器中直接增加 `industry` 字段，从 `INDUSTRY_LIST` 中随机选择
- **Rationale**：简单直接，与现有字段生成逻辑一致
- **Alternatives considered**：按广告主状态分配不同行业分布（过度设计，简化版不需要）

### 2. OS_VERSION 维度实现方案
- **Decision**：新增 `audience_type=5`，tag_value 编码区分 iOS 和 Android 版本（1x=iOS, 2x=Android）
- **Rationale**：与现有受众维度架构一致，编码规则保证 OS 和 OS_VERSION 的一致性校验简单
- **Alternatives considered**：在 ad_stat_audience 增加独立字段（字段稀疏，不符合现有架构）

### 3. 地域维度实现方案
- **Decision**：新增 `audience_type=6` COUNTRY 和 `audience_type=7` CITY，编码分区间（1xx=国家，2xxx=中国城市，3xxx=美国城市...）
- **Rationale**：两级编码天然保证联动关系，生成时先拆国家再拆城市，数值和为 100%
- **Alternatives considered**：只做城市等级 T1/T2/T3（粒度太粗，无法测试具体城市的投放效果）

### 4. REACH / FREQUENCY 实现方案
- **Decision**：新增 `data_type=5` REACH 和 `data_type=6` FREQUENCY
- **Rationale**：与现有数据类型架构完全一致，无需改索引结构，生成时按数学关系推导即可
- **Alternatives considered**：作为独立字段加入 ad_stat_data（数据冗余，破坏架构一致性）

## Risks / Trade-offs

| Risk | Mitigation |
|------|------------|
| OS 和 OS_VERSION 数据不一致 | 生成时先拆 OS，再基于 OS 数值拆 OS_VERSION，保证总和对应 |
| COUNTRY 和 CITY 数据不一致 | 生成时先拆 COUNTRY，再基于各国家数值拆对应国家的城市，保证总和对应 |
| Impression、Reach、Frequency 数学关系错误 | 生成顺序：先生成 Impression → 计算 Reach = Impression / Frequency（1.5~10 随机）→ Frequency = Impression / Reach，保证误差在 5% 以内 |
| 增量补全脚本覆盖不完整 | 脚本执行前先查询 ES 中广告主数量，执行后校验所有广告主都有 industry 字段 |
| 新字段数据量过大导致 ES 写入慢 | ad_stat_audience 已采用分批写入，继续沿用现有 batch_size 机制 |
