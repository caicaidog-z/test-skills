---
name: "test-coverage-analyzer"
description: "分析需求文档与测试用例的覆盖情况，生成可视化报告。当用户需要对比需求分析和测试用例文档、生成覆盖分析报告时调用。"
triggers:
  - "用户提供了需求分析文档（.md格式）和测试用例文档（.xlsx格式）"
  - "用户要求生成覆盖分析报告"
  - "用户要求对比需求文档和测试用例"
  - "用户提及关键词：覆盖分析、测试覆盖、用例分析、需求追溯"
---

# 测试用例覆盖分析报告生成器

## 触发条件

本Skill在以下情况下**自动触发**：

### 必要条件（满足其一即可）

1. **显式命令触发**
   - 用户提供需求分析文档路径和测试用例文档路径
   - 用户明确要求"生成覆盖分析报告"或类似指令

2. **关键词触发**
   - 用户消息中包含以下关键词组合：
     - "需求分析文档" + "测试用例" + "覆盖分析"
     - "需求文档" + "测试用例" + "对比"
     - "生成" + "覆盖报告" + "分析"

3. **文件触发**
   - 用户将 `.md` 需求文档和 `.xlsx` 测试用例放入 `input/` 文件夹
   - 用户请求分析这些文件

### 触发示例

| 用户命令 | 是否触发 | 说明 |
|---------|---------|------|
| "帮我分析需求文档和测试用例的覆盖情况" | ✅ 触发 | 包含关键词 |
| "对比需求分析和测试用例，生成报告" | ✅ 触发 | 明确请求 |
| "我有需求分析.md和测试用例.xlsx，生成覆盖分析报告" | ✅ 触发 | 提供文件+请求 |
| "分析一下这个测试用例写得好不好" | ❌ 不触发 | 缺少需求文档 |
| "帮我写一个测试用例" | ❌ 不触发 | 不涉及覆盖分析 |

## 目录结构

```
项目根目录/
├── input/                              # 输入文件夹
│   ├── 需求分析_xxx.md                 # 需求分析文档（Markdown格式）
│   └── 测试用例_xxx.xlsx               # 测试用例文档（Excel格式）
├── output/                             # 输出文件夹
│   ├── xxx_覆盖分析报告.html           # 可视化分析报告（HTML格式）
│   ├── xxx_覆盖分析报告.md             # 分析报告（Markdown格式）
│   └── xxx_覆盖分析数据.json           # 分析结果数据（JSON格式，可选）
└── skill.md                            # 本Skill配置文件
```

### 文件命名规则

输出文件根据输入文件名自动命名，以便区分不同的分析结果：

| 输入文件 | 输出文件命名 |
|---------|-------------|
| 需求分析_供应商质量等级设置档案_20260315.md | 供应商质量等级设置_覆盖分析报告.html/md/json |
| 需求分析_来料检验单_20260315.md | 来料检验单_覆盖分析报告.html/md/json |

**命名提取规则：**
- 从需求分析文档名中提取业务模块名称（如"供应商质量等级设置档案" → "供应商质量等级设置"）
- 输出文件名格式：`{业务模块名}_覆盖分析报告.{扩展名}`

## 角色设定
你是一位资深的软件质量保证（QA）专家和系统分析师，擅长进行需求可追溯性分析。

## 分析目标
基于需求分析文档中的【业务全景图】、【状态机】和【逻辑流程图】，与测试用例进行深度对标，出一份可视化对比报告。

## 功能概述

本Skill用于分析需求分析文档（Markdown格式，包含Mermaid流程图）与测试用例文档（Excel格式）之间的覆盖关系，生成包含以下内容的可视化HTML报告：

1. **覆盖率统计** - 需求测试点总数、已覆盖、未覆盖、额外覆盖
2. **业务流程覆盖分析** - 可视化展示各业务流程节点的覆盖状态
3. **黑盒测试方法分析** - 等价类划分、边界值分析、判定表、状态迁移、错误推测
4. **冗余用例识别** - 识别可合并或冗余的测试用例
5. **缺失场景分析** - 基于黑盒方法识别缺失的测试场景
6. **改进建议** - 分优先级列出补充建议
7. **导出功能** - 将报告导出到 `output/` 文件夹

## 输入要求

### 文件位置
- 需求分析文档：`input/` 文件夹下的 `.md` 文件
- 测试用例文档：`input/` 文件夹下的 `.xlsx` 文件

### 需求分析文档格式

需求分析文档应为Markdown格式，包含以下结构：

```markdown
## 【业务全景图】
- 核心商业逻辑描述
- ERP系统集成视角
- Mermaid流程图

## 【逻辑与状态机】
- 状态机图（stateDiagram-v2）
- 关键状态迁移规则

## 【深度测试点】
### 架构级
- [ ] 测试点1
- [ ] 测试点2

### 业务级
- [ ] 测试点1
- [ ] 测试点2

### 性能/安全级
- [ ] 测试点1

### ERP/MRP级
- [ ] 测试点1
```

### 测试用例文档格式

测试用例文档应为Excel格式（.xlsx），包含以下列：

| 列名 | 说明 |
|------|------|
| 模块 | 测试模块名称 |
| 测试点名称 | 测试用例名称 |
| 前置条件 | 测试前置条件 |
| 测试步骤 | 具体测试步骤 |
| 预期结果 | 预期的测试结果 |
| 备注 | 其他说明（可选） |

## 执行流程

### 步骤1：确认输入文件

自动扫描 `input/` 文件夹：
- 查找 `.md` 文件作为需求分析文档
- 查找 `.xlsx` 文件作为测试用例文档
- 如有多个文件，向用户确认使用哪个文件

### 步骤2：解析需求文档

1. 读取需求分析文档内容
2. 提取所有Mermaid流程图中的节点
3. 解析【深度测试点】章节，按层级分类：
   - 架构级测试点
   - 业务级测试点
   - 性能/安全级测试点
   - ERP/MRP级测试点
4. 提取状态机图中的状态节点和迁移规则

### 步骤3：解析测试用例文档

1. 使用pandas读取Excel文件
2. 提取所有测试用例的测试点名称、测试步骤、预期结果
3. 关键信息提取：
   - 字段校验类用例（编码、名称、数值字段）
   - 边界值测试用例
   - 业务流程测试用例
   - 功能按钮测试用例

### 步骤4：覆盖匹配分析

对每个需求测试点，在测试用例中查找匹配项：

**匹配规则：**
1. 关键词匹配 - 测试点名称与测试用例名称的关键词重叠
2. 语义匹配 - 功能描述相似的测试点
3. 流程匹配 - 流程图节点与测试步骤的对应关系

**覆盖状态分类：**
- ✅ 已覆盖 - 找到明确对应的测试用例
- ⚠️ 部分覆盖 - 测试用例覆盖了部分场景
- ❌ 未覆盖 - 未找到对应的测试用例
- ➕ 额外覆盖 - 测试用例超出需求范围

### 步骤5：黑盒测试方法分析

#### 5.1 等价类划分分析

对每个输入字段，识别：
- 有效等价类
- 无效等价类
- 覆盖情况

#### 5.2 边界值分析

识别以下边界：
- 数值范围边界（最小值、最大值、最小值-1、最大值+1）
- 长度边界
- 区间边界（如区间重叠、区间空隙）

#### 5.3 判定表分析

对复杂业务规则（如区间重叠校验），构建判定表：
- 条件组合
- 预期结果
- 测试覆盖情况

#### 5.4 状态迁移分析

根据状态机图，验证：
- 各状态是否被测试
- 状态迁移路径是否被覆盖

#### 5.5 错误推测

基于需求文档中的【风险建议/缺陷预警】，识别：
- 风险场景是否被测试
- 异常场景是否被覆盖

### 步骤6：冗余用例识别

识别以下冗余类型：
1. **功能重复** - 多个用例测试同一功能点
2. **边界值分散** - 同一字段的边界值分散在多个用例中
3. **等价类重复** - 同一等价类被多个用例覆盖

### 步骤7：生成可视化报告

生成包含以下部分的HTML报告：

#### 7.1 HTML报告标准结构

**必须严格使用以下CSS样式模板：**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{业务模块名} - 测试覆盖分析报告</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Microsoft YaHei', 'Segoe UI', Tahoma, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #e0e0e0;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        h1 {
            text-align: center;
            color: #00d4ff;
            margin-bottom: 10px;
            font-size: 2.2em;
            text-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
        }
        .subtitle {
            text-align: center;
            color: #888;
            margin-bottom: 30px;
            font-size: 1.1em;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            transition: transform 0.3s, box-shadow 0.3s;
        }
        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(0, 212, 255, 0.2);
        }
        .stat-card.covered { border-color: #00ff88; }
        .stat-card.uncovered { border-color: #ff4757; }
        .stat-card.extra { border-color: #ffa502; }
        .stat-card.total { border-color: #00d4ff; }
        .stat-card.quality { border-color: #ff6b9d; }
        .stat-number {
            font-size: 3em;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .stat-card.covered .stat-number { color: #00ff88; }
        .stat-card.uncovered .stat-number { color: #ff4757; }
        .stat-card.extra .stat-number { color: #ffa502; }
        .stat-card.total .stat-number { color: #00d4ff; }
        .stat-card.quality .stat-number { color: #ff6b9d; }
        .stat-label {
            font-size: 1.1em;
            color: #aaa;
        }
        .coverage-bar {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
            height: 30px;
            margin: 20px 0;
            overflow: hidden;
            position: relative;
        }
        .coverage-fill {
            height: 100%;
            background: linear-gradient(90deg, #00ff88, #00d4ff);
            border-radius: 10px;
            transition: width 1s ease-out;
            display: flex;
            align-items: center;
            justify-content: flex-end;
            padding-right: 15px;
            font-weight: bold;
            color: #1a1a2e;
        }
        .section {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 25px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .section-title {
            font-size: 1.5em;
            color: #00d4ff;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .section-title::before {
            content: '';
            width: 5px;
            height: 30px;
            background: linear-gradient(180deg, #00d4ff, #00ff88);
            border-radius: 3px;
        }
        .flow-section { margin-bottom: 30px; }
        .flow-title {
            font-size: 1.3em;
            color: #ffa502;
            margin-bottom: 15px;
            padding-left: 15px;
            border-left: 3px solid #ffa502;
        }
        .flow-diagram {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            padding: 20px;
            overflow-x: auto;
        }
        .flow-nodes {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            align-items: center;
        }
        .flow-node {
            padding: 10px 20px;
            border-radius: 8px;
            font-size: 0.95em;
            white-space: nowrap;
            transition: all 0.3s;
        }
        .flow-node.covered {
            background: rgba(0, 255, 136, 0.2);
            border: 1px solid #00ff88;
            color: #00ff88;
        }
        .flow-node.uncovered {
            background: rgba(255, 71, 87, 0.2);
            border: 1px solid #ff4757;
            color: #ff4757;
        }
        .flow-node.partial {
            background: rgba(255, 165, 2, 0.2);
            border: 1px solid #ffa502;
            color: #ffa502;
        }
        .flow-arrow {
            color: #666;
            font-size: 1.5em;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }
        th, td {
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        th {
            background: rgba(0, 212, 255, 0.2);
            color: #00d4ff;
            font-weight: 600;
        }
        tr:hover { background: rgba(255, 255, 255, 0.05); }
        .tag {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 500;
        }
        .tag.covered { background: rgba(0, 255, 136, 0.2); color: #00ff88; }
        .tag.uncovered { background: rgba(255, 71, 87, 0.2); color: #ff4757; }
        .tag.partial { background: rgba(255, 165, 2, 0.2); color: #ffa502; }
        .tag.extra { background: rgba(138, 43, 226, 0.2); color: #b56cff; }
        .tag.redundant { background: rgba(255, 107, 157, 0.2); color: #ff6b9d; }
        .tag.missing { background: rgba(255, 193, 7, 0.2); color: #ffc107; }
        .chart-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        .chart-box {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            padding: 20px;
        }
        .chart-title {
            text-align: center;
            color: #00d4ff;
            margin-bottom: 15px;
            font-size: 1.1em;
        }
        .test-case-item {
            background: rgba(0, 0, 0, 0.2);
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 10px;
            border-left: 4px solid #00ff88;
        }
        .test-case-item.unmatched { border-left-color: #b56cff; }
        .test-case-item.redundant { border-left-color: #ff6b9d; }
        .test-case-item.issue { border-left-color: #ffc107; }
        .test-case-name {
            font-weight: 600;
            color: #fff;
            margin-bottom: 8px;
        }
        .test-case-detail {
            font-size: 0.9em;
            color: #aaa;
        }
        .legend {
            display: flex;
            gap: 20px;
            justify-content: center;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .legend-item {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .legend-color {
            width: 20px;
            height: 20px;
            border-radius: 4px;
        }
        .legend-color.covered { background: #00ff88; }
        .legend-color.uncovered { background: #ff4757; }
        .legend-color.partial { background: #ffa502; }
        .legend-color.extra { background: #b56cff; }
        .legend-color.redundant { background: #ff6b9d; }
        .legend-color.missing { background: #ffc107; }
        .summary-box {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.1), rgba(0, 255, 136, 0.1));
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 30px;
            border: 1px solid rgba(0, 212, 255, 0.3);
        }
        .summary-title {
            color: #00d4ff;
            font-size: 1.3em;
            margin-bottom: 15px;
        }
        .summary-content {
            line-height: 1.8;
            color: #ccc;
        }
        .highlight { color: #00ff88; font-weight: 600; }
        .warning { color: #ffa502; font-weight: 600; }
        .danger { color: #ff4757; font-weight: 600; }
        .pink { color: #ff6b9d; font-weight: 600; }
        .category-section { margin-bottom: 20px; }
        .category-title {
            font-size: 1.2em;
            color: #ffa502;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .check-item {
            display: flex;
            align-items: flex-start;
            gap: 10px;
            padding: 10px 15px;
            background: rgba(0, 0, 0, 0.2);
            border-radius: 8px;
            margin-bottom: 8px;
        }
        .check-icon {
            font-size: 1.2em;
            flex-shrink: 0;
        }
        .check-text { flex: 1; }
        .check-status {
            font-size: 0.85em;
            padding: 2px 8px;
            border-radius: 4px;
        }
        .check-status.covered { background: rgba(0, 255, 136, 0.2); color: #00ff88; }
        .check-status.uncovered { background: rgba(255, 71, 87, 0.2); color: #ff4757; }
        .check-status.partial { background: rgba(255, 165, 2, 0.2); color: #ffa502; }
        .check-status.redundant { background: rgba(255, 107, 157, 0.2); color: #ff6b9d; }
        .quality-score {
            display: flex;
            align-items: center;
            gap: 20px;
            padding: 20px;
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .score-circle {
            width: 120px;
            height: 120px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2.5em;
            font-weight: bold;
            border: 5px solid;
        }
        .score-circle.good {
            border-color: #00ff88;
            color: #00ff88;
            background: rgba(0, 255, 136, 0.1);
        }
        .score-circle.medium {
            border-color: #ffa502;
            color: #ffa502;
            background: rgba(255, 165, 2, 0.1);
        }
        .score-circle.poor {
            border-color: #ff4757;
            color: #ff4757;
            background: rgba(255, 71, 87, 0.1);
        }
        .score-details { flex: 1; }
        .score-item {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        .score-item:last-child { border-bottom: none; }
        .method-badge {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 15px;
            font-size: 0.8em;
            margin-right: 5px;
            margin-bottom: 5px;
        }
        .method-badge.equivalence { background: rgba(0, 212, 255, 0.3); color: #00d4ff; }
        .method-badge.boundary { background: rgba(0, 255, 136, 0.3); color: #00ff88; }
        .method-badge.decision { background: rgba(255, 165, 2, 0.3); color: #ffa502; }
        .method-badge.state { background: rgba(138, 43, 226, 0.3); color: #b56cff; }
        .method-badge.error { background: rgba(255, 71, 87, 0.3); color: #ff4757; }
        .issue-card {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 10px;
            border-left: 4px solid;
        }
        .issue-card.critical { border-left-color: #ff4757; }
        .issue-card.major { border-left-color: #ffa502; }
        .issue-card.minor { border-left-color: #00d4ff; }
        .issue-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }
        .issue-title { font-weight: 600; color: #fff; }
        .issue-severity {
            padding: 2px 10px;
            border-radius: 10px;
            font-size: 0.8em;
        }
        .issue-severity.critical { background: rgba(255, 71, 87, 0.3); color: #ff4757; }
        .issue-severity.major { background: rgba(255, 165, 2, 0.3); color: #ffa502; }
        .issue-severity.minor { background: rgba(0, 212, 255, 0.3); color: #00d4ff; }
        .issue-desc { color: #aaa; font-size: 0.9em; margin-bottom: 10px; }
        .issue-suggestion {
            background: rgba(0, 255, 136, 0.1);
            padding: 10px;
            border-radius: 5px;
            font-size: 0.9em;
            color: #00ff88;
        }
        @media (max-width: 768px) {
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
            .chart-container { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 {业务模块名}</h1>
        <p class="subtitle">测试用例覆盖分析报告 | 生成时间: {日期}</p>

        <div class="stats-grid">
            <div class="stat-card total">
                <div class="stat-number">{总数}</div>
                <div class="stat-label">需求测试点总数</div>
            </div>
            <div class="stat-card covered">
                <div class="stat-number">{已覆盖数}</div>
                <div class="stat-label">已覆盖</div>
            </div>
            <div class="stat-card uncovered">
                <div class="stat-number">{未覆盖数}</div>
                <div class="stat-label">未覆盖</div>
            </div>
            <div class="stat-card quality">
                <div class="stat-number">{质量评级}</div>
                <div class="stat-label">用例质量评级</div>
            </div>
        </div>

        <div class="coverage-bar">
            <div class="coverage-fill" style="width: {覆盖率}%;">{覆盖率}%</div>
        </div>

        <!-- 后续章节内容... -->
    </div>
</body>
</html>
```

**关键样式要点（必须严格遵守）：**

| 元素 | 样式要求 |
|------|---------|
| 标题(h1) | `color: #00d4ff; text-shadow: 0 0 20px rgba(0, 212, 255, 0.5);` |
| 统计卡片边框 | `border-color: #颜色;`（不是border-top） |
| 数字显示类名 | `.stat-number`（不是.number） |
| 标签显示类名 | `.stat-label`（不是.label） |
| 覆盖率填充类名 | `.coverage-fill`（不是.coverage-bar-fill） |
| 图例颜色类名 | `.legend-color`（不是.legend-dot） |
| 背景 | `linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)` |

#### 7.2 Markdown报告标准结构

```markdown
# {业务模块名} - 测试覆盖分析报告

> 生成时间: {日期}

---

## 📊 覆盖率统计

| 指标 | 数量 |
|------|------|
| 需求测试点总数 | **{数字}** |
| 已覆盖 | **{数字}** |
| 未覆盖 | **{数字}** |
| 测试用例额外内容 | **{数字}** |
| **总体覆盖率** | **{百分比}%** |

### 覆盖率进度
[进度条可视化]

---

## 📋 分析摘要

主要发现列表...

---

## 🔍 黑盒测试方法分析

### 质量评分
| 测试方法 | 评分 | 状态 |
表格形式...

### 等价类划分分析
表格形式...

### 边界值分析
表格形式...

### 判定表分析
表格形式...

---

## ⚠️ 冗余用例分析

每个冗余用例包含：涉及用例、分析、优化建议

---

## ❌ 缺失测试场景

### 🔴 高优先级
卡片形式...

### 🟡 中优先级
卡片形式...

### 🔵 低优先级
卡片形式...

---

## 🔄 业务流程覆盖分析

流程图节点可视化...

---

## ❌ 未覆盖的需求测试点

按层级分类的列表...

---

## ✅ 已覆盖的需求测试点

按功能模块分类的列表...

---

## ➕ 测试用例额外覆盖的内容

超出需求范围的测试用例...

---

## 💡 综合改进建议

### 📌 用例优化建议（冗余处理）
### 🔴 高优先级 - 建议补充
### 🟡 中优先级 - 建议考虑
### 🔵 低优先级 - 可延后

---

## 📊 详细对比表格

完整对比表格...

---

*本报告由测试用例覆盖分析工具自动生成*
```

#### 7.3 报告内容要求

**必须包含的内容：**

| 章节 | HTML | MD | 说明 |
|------|------|-----|------|
| 覆盖率统计 | ✅ | ✅ | 4个统计卡片 + 进度条 |
| 分析摘要 | ✅ | ✅ | 主要发现、黑盒测试评估 |
| 黑盒测试方法分析 | ✅ | ✅ | 5种方法评分 + 详细分析表格 |
| 冗余用例分析 | ✅ | ✅ | 识别的冗余用例及优化建议 |
| 缺失测试场景 | ✅ | ✅ | 按优先级分类，包含测试方法标签 |
| 业务流程覆盖分析 | ✅ | ✅ | 可视化流程节点 |
| 未覆盖的需求测试点 | ✅ | ✅ | 按层级分类 |
| 已覆盖的需求测试点 | ✅ | ✅ | 按功能分类 |
| 测试用例额外内容 | ✅ | ✅ | 超出需求范围的内容 |
| 详细对比表格 | ✅ | ✅ | 完整的需求-用例对比 |
| 综合改进建议 | ✅ | ✅ | 分优先级的补充建议 |
| 图表 | ✅ | ❌ | Chart.js图表 |

**样式要求（HTML）：**
- 深色主题（#1a1a2e 渐变背景）
- 卡片式布局
- 不同状态使用不同颜色：
  - ✅ 已覆盖：绿色 (#00ff88)
  - ❌ 未覆盖：红色 (#ff4757)
  - ⚠️ 部分覆盖：橙色 (#ffa502)
  - ➕ 额外：紫色 (#b56cff)
  - 🔄 冗余：粉色 (#ff6b9d)

### 步骤8：导出报告

将生成的报告导出到 `output/` 文件夹，文件名根据输入文件名自动生成：

```
output/
├── {业务模块名}_覆盖分析报告.html    # HTML可视化报告
├── {业务模块名}_覆盖分析报告.md      # Markdown格式报告
└── {业务模块名}_覆盖分析数据.json    # JSON数据文件（可选）
```

**命名示例：**
- 输入：`需求分析_供应商质量等级设置档案_20260315.md`
- 输出：`供应商质量等级设置_覆盖分析报告.html/md/json`

**导出内容：**
1. **{业务模块名}_覆盖分析报告.html** - 完整的可视化分析报告（带图表）
2. **{业务模块名}_覆盖分析报告.md** - Markdown格式的分析报告（便于阅读和分享）
3. **{业务模块名}_覆盖分析数据.json** - 分析结果的结构化数据，包含：
   - 覆盖率统计
   - 测试点匹配结果
   - 黑盒测试方法评分
   - 冗余用例列表
   - 缺失场景列表
   - 改进建议

### 步骤9：预览报告

启动本地HTTP服务器预览报告：
```bash
python -m http.server 8080 --directory "<项目根目录>"
```

访问地址：`http://localhost:8080/output/{业务模块名}_覆盖分析报告.html`

## 质量评分规则

| 测试方法 | 评分标准 |
|---------|---------|
| 等价类划分 | 有效等价类覆盖度 + 无效等价类覆盖度 |
| 边界值分析 | 边界点覆盖度（min、min-1、max、max+1） |
| 判定表覆盖 | 规则组合覆盖度 |
| 状态迁移覆盖 | 状态节点覆盖度 + 迁移路径覆盖度 |
| 错误推测 | 风险场景覆盖度 |

**总体评级：**
- A级（优秀）：平均分 ≥ 85
- B级（良好）：平均分 ≥ 70
- C级（合格）：平均分 ≥ 60
- D级（不合格）：平均分 < 60

## 输出文件

所有输出文件存放在 `output/` 文件夹，文件名根据输入文件自动生成：

| 文件 | 说明 | 格式 |
|------|------|------|
| {业务模块名}_覆盖分析报告.html | 可视化分析报告（带图表） | HTML |
| {业务模块名}_覆盖分析报告.md | 分析报告（便于阅读和分享） | Markdown |
| {业务模块名}_覆盖分析数据.json | 分析结果数据 | JSON |

### JSON数据结构

```json
{
  "summary": {
    "total_requirements": 47,
    "covered_count": 32,
    "uncovered_count": 15,
    "extra_count": 3,
    "coverage_rate": "68%",
    "quality_grade": "B"
  },
  "method_scores": {
    "equivalence_partition": 85,
    "boundary_analysis": 70,
    "decision_table": 80,
    "state_transition": 50,
    "error_guessing": 75
  },
  "redundant_cases": [...],
  "missing_scenarios": [...],
  "improvement_suggestions": [...]
}
```

## 使用示例

```
用户：请帮我分析需求文档和测试用例的覆盖情况

助手：我来帮您生成测试覆盖分析报告。

正在扫描 input/ 文件夹...
- 找到需求分析文档：input/需求分析_供应商质量等级设置档案_20260315.md
- 找到测试用例文档：input/新-供应商质量等级设置.xlsx

识别业务模块：供应商质量等级设置

开始分析...
[执行分析流程]

正在导出报告到 output/ 文件夹...
- 已导出：output/供应商质量等级设置_覆盖分析报告.html
- 已导出：output/供应商质量等级设置_覆盖分析报告.md
- 已导出：output/供应商质量等级设置_覆盖分析数据.json

分析完成！
- 覆盖率：68%
- 质量评级：B级
- HTML报告：output/供应商质量等级设置_覆盖分析报告.html
- MD报告：output/供应商质量等级设置_覆盖分析报告.md
```

## 快速开始

1. 将需求分析文档（.md）放入 `input/` 文件夹
2. 将测试用例文档（.xlsx）放入 `input/` 文件夹
3. 调用本Skill执行分析
4. 查看导出的报告：`output/{业务模块名}_覆盖分析报告.html`

## 注意事项

1. **文件格式**：确保输入文件格式正确
2. **文件位置**：输入文件必须放在 `input/` 文件夹内
3. **输出位置**：报告自动导出到 `output/` 文件夹
4. **编码问题**：处理中文文件名和内容时注意编码
5. **依赖库**：需要pandas、openpyxl库处理Excel文件
6. **图表渲染**：使用Chart.js渲染可视化图表，需要网络连接

## 技术依赖

- Python 3.x
- pandas（Excel处理）
- openpyxl（Excel读取）
- Chart.js（图表渲染，CDN加载）
