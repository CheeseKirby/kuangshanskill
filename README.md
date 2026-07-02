# 矿山地质灾害监测预警 — Skill 套件

一套面向矿山地质灾害监测预警的 Claude Agent + Skill 资产，遵循 Anthropic Claude Skill 格式。基于中国矿山地质灾害监测预警标准体系（DZ/T、AQ、GB/T 系列）整理为"基线版"，所有参数均标注为"参考值，需矿区标定"。

## 仓库内容

```
.
├── mine-geohazard-expert.md                 # Agent 定义（角色 + 6 知识域 + 工作规范）
├── 矿山地质灾害监测预警专家训练方案.md          # 训练方法（如何用专业文档精炼 agent）
└── skills/                                  # 7 个领域 skill
    ├── README.md
    ├── monitoring-plan-design/              # 监测方案设计
    ├── early-warning-evaluation/            # 预警等级判定（蓝/黄/橙/红）
    ├── monitoring-data-qc/                  # 监测数据质检与异常识别
    ├── tailings-dam-safety-check/           # 尾矿库安全专项检查（AQ 2030）
    ├── slope-failure-prediction/            # 边坡临滑时刻预测（Saito/反速度/切线角）
    ├── emergency-response-playbook/         # 应急响应行动手册
    └── standard-citation-lookup/            # 标准规范引用与冲突仲裁
```

每个 skill 目录含 `SKILL.md`（入口，带 YAML frontmatter），可选 `references/`（标准条款、阈值表）、`templates/`（输出模板）、`scripts/`（数据处理脚本）。

## 使用方式

1. **作为 agent 配套**：将 `mine-geohazard-expert.md` 放入 `~/.claude/agents/`，将 `skills/` 放入项目目录。agent 在工作规范"分析流程"对应阶段按需自动加载相应 skill。
2. **独立调用**：直接以"按 `tailings-dam-safety-check` skill 检查这份尾矿库月度报告"等方式触发。

详见 [skills/README.md](skills/README.md) 与 [训练方案](矿山地质灾害监测预警专家训练方案.md)。

## 设计原则

- **单一职责**：每个 skill 只解决一个明确任务。
- **可验证输出**：判定结论必须给出依据（标准条款 / 公式 / 阈值出处）。
- **保守边界**：参数标注"参考值，需矿区标定"；不确定项标注"待确认"。
- **安全优先**：响应建议在不确定时按更高级别给出。

## 免责声明

本仓库为基线整理版，阈值与参数均为通用参考值，**不可直接用于工程决策**。正式援引应核对标准最新版本原文，矿区实际阈值必须基于本地实测数据标定。
