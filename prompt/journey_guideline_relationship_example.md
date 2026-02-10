# Journey 和 Guideline 关联机制详解

## 一、基本关系

### 1. 优先级关系
```
Guideline (高优先级) > Journey States (低优先级)
```

**含义：**
- Journey 定义"理想的对话流程"
- Guideline 定义"必须遵守的规则"
- 当两者冲突时，Guideline 优先生效

### 2. 协作关系

**Journey 负责：**
- 定义主流程框架
- 规划状态转移逻辑
- 提供结构化的对话路径

**Guideline 负责：**
- 处理边界情况
- 覆盖默认行为
- 提供跨流程的一致性规则

## 二、关联方式详解

### 方式 1：工具绑定关联

**场景：** 运维助手需要在多个场景下查询系统日志

```yaml
# Guideline 定义规则
Guideline:
  - 条件: 发现 ERROR 级别日志且数量超过 100 条/分钟
    动作: 立即告警并建议升级处理
    工具: [query_application_logs, escalate_to_senior_ops]

# Journey A: 性能诊断流程
Journey: 服务响应慢诊断
状态流程:
  检查服务状态 → 分析应用日志 (tool: query_application_logs)

# Journey B: 故障排查流程
Journey: 服务异常排查
状态流程:
  收集错误信息 → 查询错误日志 (tool: query_application_logs)
```

**运行效果：**
- 无论在哪个 Journey 中调用 `query_application_logs`
- 只要发现 ERROR 日志超过阈值，Guideline 立即生效
- 代理会优先执行告警和升级动作

### 方式 2：条件覆盖关联

**场景：** 安全规则覆盖所有流程

```yaml
# Guideline 定义安全规则
Guideline:
  - 条件: 用户要求删除生产环境数据
    动作: 拒绝操作，告知需要人工审批流程
    工具: []

  - 条件: 用户要求重启核心服务
    动作: 告知这是高风险操作，需要变更审批
    工具: [create_change_request]

# Journey: 数据库维护流程
状态流程:
  检查数据库 → 清理过期数据 → 执行删除操作

# Journey: 服务管理流程
状态流程:
  诊断服务问题 → 确认重启 → 执行重启
```

**运行效果：**
- Journey 可能设计了"执行删除"或"执行重启"状态
- 但 Guideline 会在用户提出请求时立即拦截
- 确保安全规则在所有场景下生效

### 方式 3：上下文增强关联

**场景：** 根据上下文提供额外信息

```yaml
# Guideline 提供智能提示
Guideline:
  - 条件: 客户提到要给某个具体的人转账
    动作: 查询该收款人的历史转账记录，主动提示历史账号
    工具: [query_transfer_history]

  - 条件: 用户在诊断过程中提到"昨天还好好的"
    动作: 主动查询昨天的变更记录，分析是否有配置变更
    工具: [query_change_history]

# Journey: 转账服务
状态流程:
  检查转账信息 → 确认转账 → 执行转账
  (不需要显式处理"历史记录查询"分支)

# Journey: 故障诊断
状态流程:
  收集问题信息 → 检查系统状态 → 分析根因
  (不需要显式处理"变更记录"分支)
```

**运行效果：**
- Journey 保持主流程简洁
- Guideline 在特定上下文下自动增强功能
- 代理表现更智能，无需复杂的状态分支

## 三、多 Journey 分支关联

### 模式 1：并行 Journey（独立触发）

```yaml
# 场景：不同类型的运维请求

Journey A: 性能问题诊断
触发条件:
  - 用户反馈服务响应慢
  - 用户说系统卡顿
  - 检测到性能告警

Journey B: 故障快速恢复
触发条件:
  - 用户报告服务不可用
  - 用户说访问报错
  - 检测到服务宕机

Journey C: 配置变更管理
触发条件:
  - 用户要求修改配置
  - 用户需要更新参数
  - 用户申请变更

# 通过 Guideline 处理 Journey 间切换
Guideline:
  - 条件: 在性能诊断中发现服务已宕机
    动作: 告知需要先恢复服务，引导进入故障恢复流程
    (自然触发 Journey B)

  - 条件: 在故障恢复后用户询问如何预防
    动作: 建议进行配置优化，引导进入配置变更流程
    (自然触发 Journey C)
```

**关联机制：**
- 每个 Journey 独立定义触发条件
- Guideline 负责在 Journey 间建立"桥梁"
- 代理根据对话上下文自然切换 Journey

### 模式 2：串行 Journey（流程衔接）

```yaml
# 场景：完整的运维工单处理流程

Journey 1: 问题接收与分类
状态流程:
  接收问题描述 → 分析问题类型 → 分类完成

Journey 2A: 性能问题处理（分类结果=性能）
触发条件:
  - 问题分类为性能问题
状态流程:
  性能诊断 → 优化建议 → 执行优化

Journey 2B: 故障问题处理（分类结果=故障）
触发条件:
  - 问题分类为故障问题
状态流程:
  故障定位 → 应急恢复 → 根因分析

Journey 3: 工单关闭与总结
触发条件:
  - 问题已解决
  - 用户确认满意
状态流程:
  记录处理结果 → 生成报告 → 关闭工单
```

**关联机制：**
- Journey 1 的结束状态触发 Journey 2A/2B
- Journey 2A/2B 的结束状态触发 Journey 3
- 形成完整的工单生命周期管理

### 模式 3：嵌套 Journey（主从关系）

```yaml
# 场景：复杂运维场景的分层处理

主 Journey: 数据库性能优化
状态流程:
  [*] → 性能评估
  性能评估 → 慢查询优化 (触发子Journey A)
  性能评估 → 索引优化 (触发子Journey B)
  性能评估 → 配置调优 (触发子Journey C)
  慢查询优化 → 验证效果
  索引优化 → 验证效果
  配置调优 → 验证效果
  验证效果 → [*]

子 Journey A: 慢查询分析与优化
触发条件:
  - 发现慢查询问题
状态流程:
  收集慢查询 → 分析执行计划 → 提供优化建议 → 执行优化

子 Journey B: 索引分析与创建
触发条件:
  - 需要索引优化
状态流程:
  分析表结构 → 识别缺失索引 → 生成索引方案 → 创建索引

子 Journey C: 数据库参数调优
触发条件:
  - 需要配置调优
状态流程:
  评估当前配置 → 计算推荐参数 → 应用配置 → 重启验证
```

**关联机制：**
- 主 Journey 控制整体流程
- 子 Journey 处理具体子任务
- 子 Journey 完成后返回主 Journey

### 模式 4：条件分支 Journey（决策树）

```yaml
# 场景：根据诊断结果动态选择处理路径

Journey: 智能故障处理
状态流程:
  [*] → 初步诊断
  初步诊断 → 判断问题严重程度

  # 分支 1: 低风险问题
  判断问题严重程度 → 自动修复 [严重程度=低]
  自动修复 → 验证修复结果

  # 分支 2: 中风险问题
  判断问题严重程度 → 生成修复方案 [严重程度=中]
  生成修复方案 → 用户确认
  用户确认 → 执行修复 [用户同意]
  用户确认 → 记录拒绝原因 [用户拒绝]
  执行修复 → 验证修复结果

  # 分支 3: 高风险问题
  判断问题严重程度 → 升级人工处理 [严重程度=高]
  升级人工处理 → [*]

  验证修复结果 → [*]
  记录拒绝原因 → [*]

# 配合 Guideline 处理特殊情况
Guideline:
  - 条件: 诊断过程中发现数据安全风险
    动作: 立即升级到高风险分支，不论当前严重程度评估

  - 条件: 用户明确要求人工介入
    动作: 直接跳转到升级人工处理状态
```

## 四、最佳实践

### 1. Journey 设计原则
- **保持简洁**：Journey 只定义主流程，不要试图覆盖所有边界情况
- **状态清晰**：每个状态有明确的目的和输出
- **灵活转移**：允许跳过、重访状态

### 2. Guideline 设计原则
- **处理边界**：用 Guideline 处理异常、边界、安全等横切关注点
- **保持一致**：相同的规则在所有 Journey 中一致生效
- **优先安全**：安全、合规类 Guideline 优先级最高

### 3. 关联设计原则
- **松耦合**：Journey 之间通过触发条件和 Guideline 松耦合
- **单一职责**：每个 Journey 专注一个业务场景
- **可组合**：通过 Guideline 实现 Journey 的灵活组合

### 4. 实际代码实现要点

```python
# 在 Parlant SDK 中的实现

# 1. 创建多个 Journey
journey_perf = await agent.create_journey(
    title="性能诊断",
    conditions=["服务响应慢", "系统卡顿"],
    description="诊断性能问题"
)

journey_fault = await agent.create_journey(
    title="故障恢复",
    conditions=["服务不可用", "访问报错"],
    description="快速恢复服务"
)

# 2. 创建跨 Journey 的 Guideline
await agent.create_guideline(
    condition="在任何诊断中发现服务已宕机",
    action="立即告知需要先恢复服务，然后再进行性能分析",
    tools=[]  # 这会自然引导到故障恢复 Journey
)

# 3. 在 Journey 中使用共享工具
# Journey A 中
t1 = await journey_perf.initial_state.transition_to(
    tool_state=check_service_status,
    condition="开始诊断"
)

# Journey B 中也使用相同工具
t2 = await journey_fault.initial_state.transition_to(
    tool_state=check_service_status,
    condition="开始恢复"
)

# 4. Guideline 会在工具调用时统一生效
await agent.create_guideline(
    condition="检测到服务状态异常",
    action="记录告警并通知相关人员",
    tools=[check_service_status, send_alert]
)
```

## 五、常见问题

### Q1: 如何避免 Journey 之间的冲突？
**A:** 通过明确的触发条件区分，确保每个 Journey 的触发条件互斥或有明确的优先级。

### Q2: Guideline 会打断 Journey 的执行吗？
**A:** Guideline 不会"打断"，而是"覆盖"。代理仍然知道自己在哪个 Journey 中，但会优先执行 Guideline 的动作。

### Q3: 如何实现 Journey 之间的数据传递？
**A:** 通过工具的返回值和对话上下文。Parlant 会维护对话历史，后续 Journey 可以访问之前的信息。

### Q4: 一个对话可以同时激活多个 Journey 吗？
**A:** 可以。代理会根据对话上下文灵活切换，但同一时刻通常只有一个 Journey 处于活跃状态。

### Q5: 如何测试 Journey 和 Guideline 的关联？
**A:** 设计测试用例覆盖：
- 正常流程（只走 Journey）
- 边界情况（触发 Guideline）
- Journey 切换（从 A 到 B）
- 优先级冲突（Guideline 覆盖 Journey）
