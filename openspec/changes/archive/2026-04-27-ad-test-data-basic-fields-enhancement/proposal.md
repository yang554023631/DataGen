## Why

当前广告测试数据生成器缺少真实业务分析所需的核心维度和指标，无法复现和测试常见的广告投放分析场景（如设备兼容性问题、地域投放效果分析、频次控制等）。需要增强基础字段以支持更丰富的报表开发和功能测试。

## What Changes

- **新增广告主字段**：`industry` 行业字段，包含 30 个行业枚举值
- **新增受众维度**：`audience_type=5` OS_VERSION（操作系统版本），与现有 OS 字段联动保证数据一致性
- **新增受众维度**：`audience_type=6` COUNTRY（国家），包含 5 个主要国家
- **新增受众维度**：`audience_type=7` CITY（城市），包含 TOP 20 热门城市，与国家字段联动保证一致性
- **新增数据类型**：`data_type=5` REACH（覆盖人数）和 `data_type=6` FREQUENCY（频次），生成时保证数学关系正确（Impression ≈ Reach × Frequency）
- **新增增量补全脚本**：为 ES 中已有的广告主数据补充 industry 字段

## Capabilities

### New Capabilities
- `industry-field`: 广告主行业字段生成与补全
- `os-version-audience`: 操作系统版本受众维度
- `geo-audience`: 国家和城市地域受众维度
- `reach-frequency-metrics`: 覆盖人数和频次指标

### Modified Capabilities
（无，所有改动均为新增字段和能力，不改变现有行为）

## Impact

- 主要修改 `src/constants.py` 中的枚举定义
- 修改 `src/generators/` 下的各生成器逻辑，加入新字段生成和一致性校验
- 新增 `scripts/add_industry_to_existing_advertisers.py` 增量补全脚本
- 现有 ES 数据结构向后兼容，无破坏性变更
