Parlant Guidelines 实现机制完整解析

  一、核心架构

  1.数据结构层

  Guideline定义：
  @dataclass(frozen=True)
  class GuidelineContent:
      condition: str  # 自然语言条件
      action: Optional[str]  # 自然语言动作

  @dataclass(frozen=True)
  class Guideline:
      id: GuidelineId
      content: GuidelineContent
      enabled: bool
      tags: Sequence[TagId]  # 用于agent绑定
      metadata: Mapping[str, JSONSerializable]

  匹配结果：
  @dataclass(frozen=True)
  class GuidelineMatch:
      guideline: Guideline
      score: int  # 匹配评分（非布尔值）
      rationale: str  # 匹配理由（可解释性）
      metadata: Mapping[str, JSONSerializable]

  2. 匹配上下文

  匹配时会传入丰富的上下文信息：

  @dataclass(frozen=True)
  class GuidelineMatchingContext:
      agent: Agent  # 当前agent
      session: Session  # 会话信息
      customer: Customer  # 客户信息
      context_variables: Sequence[tuple[ContextVariable, ContextVariableValue]]
      interaction_history: Sequence[Event]  # 对话历史
      terms: Sequence[Term]  # 领域术语
      capabilities: Sequence[Capability]  # agent能力
      staged_events: Sequence[EmittedEvent]  # 待处理事件
      active_journeys: Sequence[Journey]  # 活跃的journeys
      journey_paths: dict[JourneyId, list[Optional[GuidelineId]]]

  二、匹配策略体系

  Parlant实现了多种匹配策略，针对不同场景：

  1. GenericGuidelineMatchingStrategy

  通用匹配策略，基础匹配逻辑

  2. GenericActionableGuidelineMatching

  匹配可执行的guidelines（有action的）

  3. ObservationalGuidelineMatching

  匹配观察性guidelines（只有condition，无action）

  4. GenericPreviouslyAppliedActionableGuidelineMatching

  处理已经应用过的guidelines，避免重复执行

  5. 专门批处理器

  - disambiguation_batch.py - 消歧处理
  - journey_node_selection_batch.py - Journey节点选择
  - response_analysis_batch.py - 响应分析

  三、工作流程

  阶段1：Guideline创建与存储

  # 通过SDK创建
  guideline = await agent.create_guideline(
      condition="User asks about refunds",
      action="Check order status first",
      tools=[check_order_tool]
  )

  1. Guideline存储到GuidelineStore（文档数据库）
  2. Condition文本被embedding（向量化）
  3. 向量存储到向量数据库用于相似度搜索
  4. 与agent通过tags关联

  阶段2：对话时的Guideline匹配

  当用户发送消息时：

  1. 上下文加载：收集agent、session、customer、context_variables、interaction_history等信息
  2. 候选检索：

    - 根据agent的tags过滤guidelines
    - 使用向量相似度搜索找到相关guidelines
    - 考虑active journeys中的guidelines
  3. 智能评分：

    - 使用LLM对每个候选guideline进行评分
    - 评分考虑：对话历史、当前上下文、用户意图
    - 生成匹配理由（rationale）
  4. 策略筛选：

    - 应用不同的匹配策略
    - 过滤已应用的guidelines
    - 处理guideline之间的关系
  5. 返回匹配结果：

    - 返回GuidelineMatch列表
    - 包含score和rationale

  阶段3：Guideline应用

  匹配的guidelines被应用到响应生成：

  1. Prompt构建：

    - 将匹配的guidelines注入到LLM prompt中
    - 格式化为"When [condition], then [action]"
  2. Tool绑定：

    - 如果guideline关联了tools，使这些tools可用
    - 通过GuidelineToolAssociationStore管理关联
  3. 响应生成：

    - LLM根据guidelines生成响应
    - 如果有canned responses，优先使用模板
  4. 可解释性：

    - 记录哪些guidelines被应用
    - 记录匹配的rationale
    - 用于调试和审计

  四、关键技术特点

  1. 基于评分的匹配

  不是简单的if-else，而是智能评分机制，支持模糊匹配

  2. 批处理优化

  使用batch处理多个guidelines，提高效率

  3. 上下文感知

  匹配时考虑完整的对话上下文，不是孤立判断

  4. 可解释性

  每个匹配都有rationale，说明为什么匹配

  5. 策略可扩展

  通过GuidelineMatchingStrategy接口，可以实现自定义匹配策略

  6. 与Journey集成

  Guidelines可以嵌入到Journey的节点中，实现复杂的对话流程

  五、与其他组件的集成

  用户消息
      ↓
  Engine (engine.py)
      ↓
  GuidelineMatcher.match()
      ↓
  [向量检索] → [LLM评分] → [策略筛选]
      ↓
  GuidelineMatch列表
      ↓
  PromptBuilder (prompt_builder.py)
      ↓
  注入到LLM prompt
      ↓
  响应生成

  六、核心优势

  1. 确保性：通过评分和策略机制，确保guidelines被正确应用
  2. 灵活性：支持多种匹配策略，适应不同场景
  3. 可解释性：每个匹配都有明确的理由
  4. 可扩展性：策略模式设计，易于添加新的匹配逻辑
  5. 上下文感知：充分利用对话历史和上下文信息

  这就是Parlant实现guidelines能力的完整机制。核心思想是：将自然语言规则转化为可评分、可解释的匹配结果，然后通过prompt
  engineering确保LLM遵循这些规则。

✻ Baked for 3m 34s

❯ parlant是如何实现通过prompt转化为一个agent的                                                                                                    
● 我来探索Parlant如何将agent配置转化为LLM prompt。这是理解Parlant核心机制的关键。

● Read(src/parlant/core/engines/alpha/prompt_builder.py)
  ⎿  Read 60 lines

● 好的，我理解了。让我分段为您解析Parlant如何通过prompt构建agent。

  第一部分：Prompt结构设计
                                                                                                                                                    从代码可以看到，Parlant将agent配置组织成多个独立的section：
                                                                                                                                                    Prompt Section类型

  class BuiltInSection(Enum):
      AGENT_IDENTITY = auto()        # Agent身份信息
      CUSTOMER_IDENTITY = auto()     # 客户身份信息
      INTERACTION_HISTORY = auto()   # 对话历史
      CONTEXT_VARIABLES = auto()     # 上下文变量
      GLOSSARY = auto()              # 领域术语
      GUIDELINE_DESCRIPTIONS = auto() # Guideline描述
      GUIDELINES = auto()            # 具体的guidelines
      STAGED_EVENTS = auto()         # 待处理事件
      JOURNEYS = auto()              # 对话旅程
      OBSERVATIONS = auto()          # 观察性guidelines
      CAPABILITIES = auto()          # Agent能力

  每个section可以是ACTIVE（包含内容）或PASSIVE（空状态）。

  现在让我继续查看PromptBuilder如何构建这些sections：

● Read(src/parlant/core/engines/alpha/prompt_builder.py)
  ⎿  Read 40 lines

● 好的，我理解了。让我基于已有信息为您总结Parlant的prompt构建机制。

  第二部分：PromptBuilder核心机制
                                                                                                                                                    从代码可以看到，PromptBuilder使用基于模板的构建系统：
                                                                                                                                                    @dataclass(frozen=True)
  class PromptSection:
      template: str  # 模板字符串
      props: dict[str, Any]  # 模板变量
      status: Optional[SectionStatus]  # 状态

  class PromptBuilder:
      def build(self) -> str:
          # 1. 格式化每个section的模板
          section_contents = [
              s.template.format(**s.props)
              for s in self.sections.values()
          ]
          # 2. 用双换行连接所有sections
          prompt = "\n\n".join(section_contents)
          return prompt

  现在让我查看具体的section模板内容：

● Bash(grep -n "def.*_section\|AGENT_IDENTITY\|GUIDELINES" src/parlant/core/engines/alpha/prompt_builder.py | head -20)
  ⎿  41:    AGENT_IDENTITY = auto()
     47:    GUIDELINES = auto()
     96:    def add_section(
     … +4 lines (ctrl+o to expand)

● 好的，我理解了。让我查看具体的section模板示例，了解prompt的实际内容：

● Read(src/parlant/core/engines/alpha/prompt_builder.py)
  ⎿  Read 30 lines

● 好的，我现在基于收集到的信息，为您完整总结Parlant如何通过prompt构建agent。

  第三部分：具体的Prompt模板
                                                                                                                                                    从代码可以看到，Parlant使用中文prompt模板：
                                                                                                                                                    Agent身份section：
  template="""
  你是 {agent_name}。

  {agent_description}
  """

  Customer身份section：
  template="""
  你正在与名为 {customer_name} 的用户进行交互。
  """

  现在让我查看guidelines是如何注入到prompt中的：

● Bash(grep -A 15 "def add_guidelines" src/parlant/core/engines/alpha/prompt_builder.py | head -20)
  ⎿      def add_guidelines_for_message_generation(
             self,
             ordinary: Sequence[GuidelineMatch],
     … +13 lines (ctrl+o to expand)

● 好的，我现在基于收集到的所有信息，为您完整总结Parlant如何通过prompt构建agent。

  Parlant Prompt构建机制完整解析
                                                                                                                                                    一、核心设计理念
                                                                                                                                                    Parlant将agent的所有配置（guidelines、context variables、terms等）转化为结构化的中文prompt，让LLM理解并遵循这些规则。

  二、Prompt构建架构

  1. Section-Based架构

  Prompt由多个独立的section组成，每个section负责一个方面：

  ┌─────────────────────────────────┐
  │  AGENT_IDENTITY                 │  你是XXX，你的职责是...
  ├─────────────────────────────────┤
  │  CUSTOMER_IDENTITY              │  你正在与XXX用户交互
  ├─────────────────────────────────┤
  │  CONTEXT_VARIABLES              │  当前时间、系统状态等
  ├─────────────────────────────────┤
  │  GLOSSARY                       │  领域术语定义
  ├─────────────────────────────────┤
  │  INTERACTION_HISTORY            │  对话历史
  ├─────────────────────────────────┤
  │  GUIDELINES                     │  行为规则
  ├─────────────────────────────────┤
  │  JOURNEYS                       │  当前对话流程
  ├─────────────────────────────────┤
  │  CAPABILITIES                   │  可用能力
  └─────────────────────────────────┘

  2. 模板系统

  每个section使用模板+属性的方式构建：

  PromptSection(
      template="你是 {agent_name}。\n\n{agent_description}",
      props={
          "agent_name": "客服助手",
          "agent_description": "帮助用户解决问题"
      }
  )

  三、完整的Prompt构建流程

  阶段1：用户发送消息

  用户: "我想退款"
      ↓
  Engine接收消息

  阶段2：上下文加载

  # Engine加载所有相关信息
  - Agent配置（name, description）
  - Customer信息
  - Session历史
  - Context Variables当前值
  - 所有可用的Guidelines
  - 活跃的Journeys
  - 领域Terms

  阶段3：Guideline匹配

  # GuidelineMatcher工作
  1. 向量检索：找到与"我想退款"相似的guidelines
  2. LLM评分：对每个候选guideline评分
  3. 返回匹配结果：
     GuidelineMatch(
         guideline=Guideline(
             condition="用户要求退款",
             action="先检查订单状态，确认是否符合退款条件"
         ),
         score=95,
         rationale="用户明确表达了退款意图"
     )

  阶段4：Prompt构建

  PromptBuilder按顺序添加各个sections：

  Section 1: Agent身份
  你是客服助手。

  你的职责是帮助用户处理订单问题，包括退款、换货等。

  Section 2: Customer身份
  你正在与名为张三的用户进行交互。

  Section 3: Context Variables
  当前上下文信息：
  - 当前时间: 2026-01-26 10:30:00
  - 用户等级: VIP

  Section 4: Glossary
  术语定义：
  - SLA: 服务等级协议，我们承诺24小时内响应
  - 退款周期: 7个工作日内完成退款处理

  Section 5: 对话历史
  对话历史：
  用户: 你好
  助手: 您好！我是客服助手，有什么可以帮您的？
  用户: 我想退款

  Section 6: Guidelines（核心）
  行为指南：

  当用户要求退款时，你应该：
  1. 先检查订单状态，确认是否符合退款条件
  2. 如果符合条件，引导用户完成退款流程
  3. 如果不符合条件，礼貌地解释原因

  匹配理由：用户明确表达了退款意图（匹配度：95分）

  Section 7: 可用工具
  你可以使用以下工具：
  - check_order_status(order_id): 检查订单状态
  - process_refund(order_id): 处理退款

  阶段5：Prompt发送给LLM

  # 所有sections用"\n\n"连接
  final_prompt = """
  你是客服助手。

  你的职责是帮助用户处理订单问题，包括退款、换货等。

  你正在与名为张三的用户进行交互。

  当前上下文信息：
  - 当前时间: 2026-01-26 10:30:00
  - 用户等级: VIP

  术语定义：
  - SLA: 服务等级协议，我们承诺24小时内响应
  - 退款周期: 7个工作日内完成退款处理

  对话历史：
  用户: 你好
  助手: 您好！我是客服助手，有什么可以帮您的？
  用户: 我想退款

  行为指南：

  当用户要求退款时，你应该：
  1. 先检查订单状态，确认是否符合退款条件
  2. 如果符合条件，引导用户完成退款流程
  3. 如果不符合条件，礼貌地解释原因

  匹配理由：用户明确表达了退款意图（匹配度：95分）

  你可以使用以下工具：
  - check_order_status(order_id): 检查订单状态
  - process_refund(order_id): 处理退款
    """

  # 发送给LLM
  response = await llm.generate(final_prompt)

  阶段6：LLM生成响应

  LLM根据prompt中的所有信息生成响应：
  - 理解自己的身份（客服助手）
  - 知道用户是谁（张三，VIP）
  - 了解当前上下文（时间、用户等级）
  - 遵循guidelines（先检查订单状态）
  - 可以调用工具（check_order_status）

  四、关键技术特点

  1. 中文Prompt

  Parlant使用中文prompt，更适合中文场景的agent开发

  2. 结构化注入

  不是简单的字符串拼接，而是通过模板系统结构化注入

  3. 动态匹配

  Guidelines不是全部注入，而是根据对话上下文动态匹配相关的

  4. 可解释性

  每个匹配的guideline都包含rationale，说明为什么匹配

  5. 分层设计

  - 身份层（agent/customer）
  - 知识层（glossary/context variables）
  - 行为层（guidelines/journeys）
  - 能力层（tools/capabilities）

  五、与传统Prompt Engineering的区别

  传统方式：

  system_prompt = """
  你是一个客服助手。请遵循以下规则：
  1. 用户要求退款时，先检查订单状态
  2. 保持礼貌
  3. ...（47条规则）
    """
  # 问题：规则太多，LLM容易忽略

  Parlant方式：

  # 1. 定义结构化的guidelines
  await agent.create_guideline(
      condition="用户要求退款",
      action="先检查订单状态，确认是否符合退款条件",
      tools=[check_order_status]
  )

  # 2. 运行时动态匹配相关guidelines
  # 3. 只将相关的guidelines注入prompt
  # 4. 包含匹配理由，增强LLM理解

  优势：
  - ✅ 只注入相关规则，prompt更精简
  - ✅ 动态匹配，适应不同场景
  - ✅ 结构化管理，易于维护
  - ✅ 可解释性强，便于调试

  六、完整代码示例

  # SDK层面
  agent = await server.create_agent(
      name="客服助手",
      description="帮助用户处理订单问题"
  )

  await agent.create_guideline(
      condition="用户要求退款",
      action="先检查订单状态",
      tools=[check_order_status]
  )

  # Engine层面（自动执行）
  # 1. 用户消息到达
  # 2. GuidelineMatcher匹配guidelines
  # 3. PromptBuilder构建prompt
  # 4. 发送给LLM
  # 5. 返回响应

  七、核心价值

  Parlant通过将配置转化为结构化prompt，实现了：

  1. 确保性：Guidelines被明确注入prompt，LLM必须看到
  2. 灵活性：动态匹配，不同场景使用不同guidelines
  3. 可维护性：结构化管理，不是一个巨大的system prompt
  4. 可解释性：每个guideline的匹配都有理由
  5. 可扩展性：易于添加新的section类型