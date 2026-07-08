# 矿山地质灾害监测预警 — Skill 套件

本目录是为 `mine-geohazard-expert` agent 配套的领域 skill 集合，遵循 Anthropic Claude Skill 格式。


每个 skill 目录包含：

```
<skill-name>/
├── SKILL.md            # 必备 — 入口文件，含 YAML frontmatter（name/description）
├── references/         # 可选 — 标准条款摘录、公式、阈值表
├── templates/          # 可选 — 输出模板（监测设计书/月报/预警单等）
└── scripts/            # 可选 — Python/Bash 数据处理脚本
```

## skill 目录

| Skill | 触发场景 | 主要输出 |
|-------|---------|---------|
| [monitoring-plan-design](monitoring-plan-design/) | 给定矿山类型、灾害源、规模 → 设计监测方案 | 监测项目清单、布点图说明、采样频率、设备选型、预算量级 |
| [early-warning-evaluation](early-warning-evaluation/) | 给定监测数据 → 判定预警等级 | 蓝/黄/橙/红 判定，判据链路，建议响应 |
| [monitoring-data-qc](monitoring-data-qc/) | 监测数据质检与异常模式识别 | 数据清洗结论、异常分类、设备故障 vs 真实变形鉴别 |
| [tailings-dam-safety-check](tailings-dam-safety-check/) | 尾矿库浸润线/干滩/坝坡专项检查 | AQ 2030 合规对照表、安全度评估、整改建议 |
| [slope-failure-prediction](slope-failure-prediction/) | 边坡变形数据 → 临滑时刻估计 | Saito/反速度/切线角法计算与不确定度 |
| [emergency-response-playbook](emergency-response-playbook/) | 预警等级触发 → 响应行动 | 四级响应清单、处置措施决策树、撤离方案 |
| [standard-citation-lookup](standard-citation-lookup/) | 任意问题 → 适用标准与条款 | 标准编号、条款编号、原文摘要、冲突仲裁 |

## 如何使用

1. **作为 agent 配套**：`mine-geohazard-expert` agent 在工作规范"分析流程"对应阶段会按需加载相应 skill。例如：
   - 进入"对标"步骤 → 加载 `standard-citation-lookup`
   - 进入"判断"步骤 → 加载 `early-warning-evaluation`
   - 进入"建议"步骤 → 加载 `emergency-response-playbook`
2. **独立调用**：用户也可直接以"按 `tailings-dam-safety-check` skill 检查这份尾矿库月度报告"的方式触发。
3. **持续迭代**：每个 skill 的 `references/` 是可扩充的——后续投喂真实标准条款全文、案例报告、监测数据样例后，对应的参考目录会被精炼。

## 设计原则

- **单一职责**：每个 skill 只解决一个明确任务。
- **可验证输出**：判定结论必须给出依据（标准条款 / 公式 / 阈值出处）。
- **保守边界**：参数标注"参考值，需矿区标定"；不确定项标注"待确认"。
- **安全优先**：响应建议在不确定时按更高级别给出。

## 状态

| Skill | 状态 | 上次更新 |
|-------|------|---------|
| monitoring-plan-design | ✅ 基线 | 2026-06-22 |
| early-warning-evaluation | ✅ 基线 | 2026-06-22 |
| monitoring-data-qc | ✅ 基线 | 2026-06-22 |
| tailings-dam-safety-check | ✅ 基线 | 2026-06-22 |
| slope-failure-prediction | ✅ 基线 | 2026-06-22 |
| emergency-response-playbook | ✅ 基线 | 2026-06-22 |
| standard-citation-lookup | ✅ 基线 | 2026-06-22 |

> "基线"表示按已知中国矿山地质灾害监测预警标准体系结构整理；待权威条款全文与真实案例数据投入后可升级为"标定版"。
