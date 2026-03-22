# 🚀 UE-Agent 开发计划

> **版本**: 1.0
> **创建时间**: 2026-03-21
> **关联文档**: [UE-Agent-Team-Design.md](./UE-Agent-Team-Design.md)
> **项目路径**: `/Users/dehuaibao/Documents/Unreal Projects/POLYGONCityPack 5.6`
> **文档路径**: `Docs/开发文档/`

---

## 📁 项目文件结构

```
POLYGONCityPack 5.6/
├── Content/                    # UE 资产
│   └── PolygonCity/
│       ├── Meshes/            # 模型资产 (392个)
│       ├── Materials/         # 材质
│       └── Textures/          # 贴图
│
└── Docs/
    └── 开发文档/
        ├── UE-Agent-Team-Design.md    # 架构设计文档
        ├── UE-Agent-Dev-Plan.md       # 开发计划（本文件）
        └── knowledge_base/            # 知识库
            ├── assets/                # 资产清单
            │   └── asset_inventory.yaml
            └── rules/                 # 规则库
                ├── base_rules.yaml
                ├── internal_rules/
                │   ├── building/
                │   └── road/
                └── cross_module_rules/
```

---

## 📋 开发阶段总览

```
Phase 0: 基础建设 ──→ Phase 1: 能摆出来 ──→ Phase 2: 摆得对 ──→ Phase 3: 摆得聪明
   ↓                    ↓                   ↓                  ↓
 知识库+规则          执行Agent           质检Agent          学习Agent+规划Agent
```

---

## Phase 0: 基础建设

**目标**: 搭建知识库骨架 + 编写基础规则

### 任务清单

| # | 任务 | 负责人 | 状态 | 备注 |
|---|------|--------|------|------|
| 0.1 | 创建知识库目录结构 | 大熊 | ✅ | 已完成 |
| 0.2 | 编写基础物理规则（禁止浮空、禁止穿插） | 大熊 | ✅ | base_rules.yaml (6条规则) |
| 0.3 | 编写道路模块规则（镜像、连接） | 大熊 | ✅ | road/mirror.yaml |
| 0.4 | 编写建筑模块规则（层叠、门窗） | 大熊 | ✅ | building/stacking.yaml |
| 0.5 | 编写模块间关联规则（建筑-道路） | 大熊 | ✅ | cross_module_rules/building_road.yaml |
| 0.6 | 确认 UE Python API 可用 | 多来A梦 | ⬜ | 关键前置条件 |
| 0.7 | 扫描项目资产清单 | 大熊 | ✅ | 392个资产已登记 |

### 产出物

```
knowledge_base/
├── rules/
│   ├── base_rules.yaml           # 物理约束
│   ├── internal_rules/
│   │   ├── road/
│   │   │   └── mirror.yaml
│   │   └── building/
│   │       └── stacking.yaml
│   └── cross_module_rules/
│       └── building_road.yaml
└── assets/
    └── asset_inventory.yaml      # 资产清单
```

### 完成标准

- [x] 知识库目录创建完成
- [x] 至少 10 条基础规则编写完成 ✅ (已编写 18+ 条规则)
- [ ] UE Python API 验证通过
- [x] 资产清单生成

---

## Phase 1: 能摆出来

**目标**: 执行 Agent 能根据规则在 UE 中摆放资产

### 任务清单

| # | 任务 | 负责人 | 状态 | 备注 |
|---|------|--------|------|------|
| 1.1 | 开发资产扫描器 | 大熊 | ⬜ | 扫描 UE 项目资产元数据 |
| 1.2 | 开发规则解析器 | 大熊 | ⬜ | 读取 YAML 规则并解析 |
| 1.3 | 开发 UE 摆放接口 | 多来A梦 | ⬜ | Python API 封装 |
| 1.4 | 开发基础执行 Agent | 大熊 | ⬜ | 读取计划 → 执行摆放 |
| 1.5 | 测试：单资产摆放 | 全员 | ⬜ | 放一个物体到场景 |
| 1.6 | 测试：道路镜像摆放 | 全员 | ⬜ | 验证规则执行 |

### 执行 Agent MVP 功能

```
输入: 摆放计划 JSON
├── asset_path: "SM_Road_Half"
├── location: [100, 0, 0]
├── rotation: [0, 0, 0]
└── rules: ["road_mirror_001"]

处理:
1. 解析规则 → 获取镜像配置
2. 放置原始模型
3. 复制 + 旋转 + 偏移

输出: 摆放结果
├── success: true/false
├── placed_actors: [...]
└── errors: [...]
```

### 完成标准

- [ ] 能扫描出项目所有可用资产
- [ ] 能解析 YAML 规则
- [ ] 能在 UE 中放置单个资产
- [ ] 能执行道路镜像规则
- [ ] 有正反馈：看到东西摆出来了

---

## Phase 2: 摆得对

**目标**: 质检 Agent 能检测摆放问题

### 任务清单

| # | 任务 | 负责人 | 状态 | 备注 |
|---|------|--------|------|------|
| 2.1 | 开发 UE 截图功能 | 大熊 | ⬜ | 固定机位截图 |
| 2.2 | 开发浮空检测（射线） | 大熊 | ⬜ | UE 原生检测 |
| 2.3 | 开发穿插检测（碰撞） | 大熊 | ⬜ | UE 原生检测 |
| 2.4 | 集成 VLM 对比功能 | 大熊 | ⬜ | 视觉对比 |
| 2.5 | 开发质检报告生成 | 大熊 | ⬜ | 结构化问题报告 |
| 2.6 | 测试：质检流程闭环 | 全员 | ⬜ | 摆放 → 检测 → 报告 |

### 质检报告格式

```yaml
report_id: "20260321_001"
timestamp: "2026-03-21 18:00:00"

checks:
  - type: floating
    status: fail
    actor: "SM_Trash_01"
    details: "距离地面 0.5 米"

  - type: overlap
    status: pass
    actors: ["SM_Road_01", "SM_Building_01"]

  - type: visual_match
    status: warn
    details: "与参考图相似度 78%"

issues:
  - severity: high
    type: floating
    actor: "SM_Trash_01"
    suggestion: "调整 Y 坐标下移 0.5 米"
```

### 完成标准

- [ ] 能检测浮空资产
- [ ] 能检测穿插资产
- [ ] 能生成结构化质检报告
- [ ] VLM 对比功能可用

---

## Phase 3: 摆得聪明

**目标**: 学习 Agent 能归纳规则 + 规划 Agent 能出计划

### 任务清单

| # | 任务 | 负责人 | 状态 | 备注 |
|---|------|--------|------|------|
| 3.1 | 开发学习 Agent：错误分析 | 大熊 | ⬜ | 从质检报告找根因 |
| 3.2 | 开发学习 Agent：规则归纳 | 大熊 | ⬜ | 从错误抽象规则 |
| 3.3 | 开发学习 Agent：人工确认 | 大熊 | ⬜ | 生成前询问用户 |
| 3.4 | 开发规划 Agent：需求解析 | 大熊 | ⬜ | 听懂人话 |
| 3.5 | 开发规划 Agent：计划生成 | 大熊 | ⬜ | 出摆放计划 JSON |
| 3.6 | 开发 Skill 库管理 | 大熊 | ⬜ | 保存/复用场景模板 |
| 3.7 | 测试：完整闭环 | 全员 | ⬜ | 需求 → 规划 → 执行 → 质检 → 学习 |

### 规划 Agent 输出示例

```json
{
  "plan_id": "plan_001",
  "request": "摆一段城市道路",
  "steps": [
    {
      "step": 1,
      "action": "place",
      "asset": "SM_Road_Half",
      "location": [0, 0, 0],
      "rules": ["road_mirror_001"]
    },
    {
      "step": 2,
      "action": "place",
      "asset": "SM_Road_Half",
      "location": [10, 0, 0],
      "rules": ["road_mirror_001"]
    },
    {
      "step": 3,
      "action": "place",
      "asset": "SM_StreetLight",
      "rules": ["streetlight_along_road"],
      "params": {
        "interval": 15,
        "side": "both"
      }
    }
  ]
}
```

### 完成标准

- [ ] 能从错误归纳新规则
- [ ] 归纳规则前能询问用户确认
- [ ] 能理解简单需求并出计划
- [ ] 能保存成功的场景为 Skill

---

## 🎯 当前阶段

```
▶ Phase 0: 基础建设 [即将完成，等待UE Python API确认]
```

### 下一步行动

| 优先级 | 行动 | 负责人 | 状态 |
|--------|------|--------|------|
| 🔴 现在 | 确认 UE Python API 可用 | 多来A梦 | ⬜ 待确认 |
| 🟢 已完成 | 扫描项目资产清单 | 大熊 | ✅ |
| 🟢 已完成 | 编写基础物理规则 | 大熊 | ✅ |
| 🟢 已完成 | 编写道路镜像规则 | 大熊 | ✅ |
| 🟢 已完成 | 编写建筑层叠规则 | 大熊 | ✅ |
| 🟢 已完成 | 编写建筑-道路关联规则 | 大熊 | ✅ |

---

## 📊 进度追踪

| 阶段 | 状态 | 开始时间 | 完成时间 |
|------|------|----------|----------|
| Phase 0 | 🔄 90%完成 | 2026-03-21 | - |
| Phase 1 | ⬜ 未开始 | - | - |
| Phase 2 | ⬜ 未开始 | - | - |
| Phase 3 | ⬜ 未开始 | - | - |

---

## 📝 备注

### 开发原则

1. **先跑通再优化** - 每个阶段都要有可演示的产出
2. **用户参与闭环** - 关键决策需要人工确认
3. **规则透明可查** - 所有规则都在 YAML 中可见
4. **错误可追溯** - 每个错误都有日志和原因

### 风险项

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| UE Python API 不可用 | 阻塞 Phase 1 | 提前验证，备选方案 |
| 规则表达力不足 | 规则覆盖不全 | 分层设计，逐步扩展 |
| VLM 对比不准 | 质检误判 | 结合 UE 原生检测 |

---

*文档版本：1.0 | 创建时间：2026-03-21*