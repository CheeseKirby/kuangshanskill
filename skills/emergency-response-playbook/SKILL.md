---
name: emergency-response-playbook
description: 矿山地质灾害应急响应剧本。给定灾种、预警等级、现场条件，输出四级响应行动清单、6 类工程处置决策树、撤离方案、上报路径与信息模板。遵循《国家突发地质灾害应急预案》《尾矿库安全监督管理规定》（应急部令第 38 号）。
triggers:
  - 应急响应
  - 应急预案
  - 撤离
  - 撤离方案
  - 撤离半径
  - 处置
  - 处置措施
  - 工程处置
  - 怎么办
  - 怎么处置
  - 应对
  - 措施
  - 建议
  - 削坡
  - 反压
  - 排水疏干
  - 支挡加固
  - 上报
  - 响应等级
  - 现场处置
  - 应急演练
  - 警戒
when_to_load: 预警等级达到黄/橙/红需要响应行动，或编写应急预案、设计撤离方案时
---

# 应急响应剧本

## 何时使用本 skill

- 预警等级达到黄/橙/红，需要立即给出响应行动
- 编制 / 修订矿山应急预案
- 应急演练剧本设计
- 真实事件后的复盘对照

## 输入要素

1. **灾种**：滑坡 / 崩塌 / 泥石流 / 采空区 / 尾矿库 / 突水 / 岩爆
2. **预警等级**：蓝/黄/橙/红
3. **影响范围**：受威胁人员、设备、生产线、下游
4. **当前时刻**：白班 / 夜班 / 节假日
5. **气象**：是否降雨、能见度
6. **可用资源**：应急队伍、装备、避险路线

## 四级响应总览

| 等级 | 触发条件 | 响应主体 | 关键动作 | 撤离 |
|------|---------|---------|---------|------|
| Ⅳ蓝 | 蓝色预警发布 | 矿企监测班组 | 加密观测、班前通报 | 不撤离 |
| Ⅲ黄 | 黄色预警 | 矿企技术与安全部 | 加密 1 次/4h、巡查、设警戒线、限制坡顶/坡脚作业 | 准备 |
| Ⅱ橙 | 橙色预警 | 矿企应急办 + 县级应急局 | 实时监测、专家会商、停止受威胁区作业、撤离非必要人员 | 撤离受威胁区作业人员 |
| Ⅰ红 | 红色预警 | 矿企 + 省/市/县应急部门联动 | 全员立即撤离、封闭警戒、启动应急预案、上报上级 | 全员立即撤离 |

详细流程见 [references/response-actions.md](references/response-actions.md)。

## 6 类工程处置措施决策树

```
变形阶段？
├── 等速蠕变（黄）
│   → 排水疏干 + 加密监测 + 必要时支挡加固
├── 加速初期（橙）
│   → 反压坡脚 + 排水 + 撤离非必要人员
│   → 必要时被动加固（重力式反压最快）
│   → 严禁进行减载/卸荷类主动开挖
└── 加速末期（红）
    → 立即撤离 + 实时监测
    → 不进行主动工程；待稳定后再评估
```

详见 [references/engineering-measures.md](references/engineering-measures.md)。

## 各灾种响应剧本

### 滑坡
- [references/playbook-landslide.md](references/playbook-landslide.md)

### 崩塌
- [references/playbook-rockfall.md](references/playbook-rockfall.md)

### 泥石流
- [references/playbook-debris-flow.md](references/playbook-debris-flow.md)

### 尾矿库
- [references/playbook-tailings.md](references/playbook-tailings.md)

### 采空区塌陷
- [references/playbook-subsidence.md](references/playbook-subsidence.md)

### 矿坑突水
- [references/playbook-water-inrush.md](references/playbook-water-inrush.md)

### 岩爆/冲击地压
- [references/playbook-rockburst.md](references/playbook-rockburst.md)

## 撤离方案设计要点

详见 [references/evacuation-design.md](references/evacuation-design.md)：

- 撤离半径：滑坡 ≥ 滑距估计值；尾矿库按溃坝淹没分析；泥石流按沟道纵剖面演进；崩塌按抛掷距离 + 弹跳系数
- 撤离时间窗：从预警发布到全员到达安全区的总时长应 < 模型预测临滑剩余时间的 30%
- 撤离路径：必须绕开沟谷正下方、滑坡运动方向
- 集合点：高地、空旷、远离次生灾害
- 点名机制：撤离后必须 100% 清点

## 信息报告模板

详见 [templates/incident-report.md](templates/incident-report.md) 与 [templates/warning-notice.md](templates/warning-notice.md)。

### 上报时限
- 红色：发现后 30 分钟内电话报；2 小时内书面报
- 橙色：1 小时内电话；4 小时内书面
- 黄色：4 小时内书面
- 蓝色：纳入日常报告即可

### 上报对象
- 矿企内部：法定代表人、矿长、安全总监、值班领导
- 外部：县级应急 + 自然资源 + 公安；红色追加省级与国家应急部
- 尾矿库：另增加水利、生态环境部门

## 自检清单

- [ ] 是否核对了预警等级与响应等级一致？
- [ ] 撤离半径是否覆盖所有潜在影响范围？
- [ ] 撤离路径是否避开次生灾害方向？
- [ ] 是否有备用撤离路径？
- [ ] 上报路径与时限是否清晰？
- [ ] 工程处置是否符合"先稳后动"原则？
- [ ] 是否安排了响应解除后的复盘？

## 引用法规与标准

- **《国家突发地质灾害应急预案》**（国办函）
- **《生产安全事故应急预案管理办法》**（应急部令第 2 号）
- **《尾矿库安全监督管理规定》**（应急部令第 38 号）
- **GB/T 29639-2020** 生产经营单位生产安全事故应急预案编制导则
- **DZ/T 0287-2015** 矿山地质环境监测技术规程
- **AQ 2030-2010** 尾矿库安全监测技术规范
