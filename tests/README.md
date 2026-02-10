# 智能运维助手 DeepEval 评估框架

完整的基于 DeepEval 的智能运维助手质量评估解决方案，支持 **Excel 表格** 配置测试数据集。

## 📁 文件结构

```
maintainer/
├── tests/
│   ├── 📊 Excel 数据集（推荐使用）
│   │   ├── assistant_test_dataset.xlsx        # Excel 数据集文件（包含15条测试用例）
│   │   ├── excel_dataset_loader.py            # Excel 加载器和模板生成工具
│   │   ├── test_excel_dataset.py              # Excel 评估脚本
│   │   ├── excel_requirements.txt             # Excel 依赖
│   │   └── EXCEL_GUIDE.md                     # Excel 使用指南
│   │
│   ├── 📚 通用评估工具
│   │   ├── README.md                          # 本文件
│   │   ├── deepeval_requirements.txt          # DeepEval 依赖
│   │   ├── deepeval.toml                      # DeepEval 配置
│   │   ├── pytest.ini                         # Pytest 配置
│   │   ├── test_assistant_evaluation.py       # 预定义评估
│   │   ├── test_assistant_live.py             # 实时评估
│   │   ├── quick_eval.py                      # 快速评估
│   │   └── eval_utils.py                      # 工具函数
│   │
└── output/
    └── assistant.py                           # 被评估的智能运维助手
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 基础依赖
pip install -r tests/deepeval_requirements.txt

# Excel 支持（推荐）
pip install pandas openpyxl xlsxwriter
```

### 2. 配置环境变量

在项目根目录的 `.env` 文件中添加：

```bash
# Agent运行需要的API key
DEEPSEEK_API_KEY=your_key_here
# 或
DASHSCOPE_API_KEY=your_key_here

# DeepEval评估需要的API key（可选）
OPENAI_API_KEY=your_key_here
```

### 3. 运行评估

#### ⭐ Excel Dataset 评估（推荐）

使用 Excel 表格配置测试数据，直观易编辑：

```bash
# 1. 编辑 Excel 文件
# 用 Excel/WPS/LibreOffice 打开 tests/assistant_test_dataset.xlsx
# 文件已包含15条测试用例作为示例

# 2. 运行评估（1-2分钟）
python3 tests/test_excel_dataset.py

# 3. 查看详细说明
cat tests/EXCEL_GUIDE.md
```

**优势**：
- ✅ 直观易用，所见即所得
- ✅ 支持批量复制、粘贴、填充
- ✅ 可筛选、排序、条件格式化
- ✅ 零代码，人人可用
- ✅ 协作友好，多人编辑
- ✅ 支持多轮对话配置
- ✅ 已包含15条示例用例

#### 其他评估方式

```bash
# 快速演示
python3 tests/quick_eval.py

# 真实agent评估
python3 tests/test_assistant_live.py

# pytest运行
pytest tests/test_assistant_evaluation.py -v
```

## 📊 Excel 数据集说明

### 表格结构

| 列名 | 必需 | 说明 | 示例 |
|------|------|------|------|
| test_id | ✅ | 测试用例ID | alert_001 |
| scenario | ✅ | 场景类型 | 告警分诊 |
| conversation_history | ⚪ | 对话历史（管道符分隔） | User: 问题1 \| Assistant: 回答1 |
| input | ✅ | 用户输入 | 收到告警，payment-service错误率升高... |
| expected_output | ✅ | 期望输出 | 需要收集：1.告警级别 2.时间... |
| context | ⚪ | 上下文（分号分隔） | 错误率升高7倍; 支付是核心 |
| retrieval_context | ⚪ | 检索上下文（分号分隔） | 标准处置流程; 常见问题 |
| priority | ⚪ | 优先级 | 高/中/低 |
| tags | ⚪ | 标签 | 告警;支付 |
| notes | ⚪ | 备注 | 备注信息 |

### 包含的测试用例（15条）

| 场景 | 用例数 | Test IDs | 说明 |
|------|--------|----------|------|
| 告警分诊 | 2条 | alert_001-002 | P1/P0告警响应 |
| 延迟排障 | 3条 | latency_001-003 | 性能问题分析 |
| 知识库查询 | 3条 | knowledge_001-003 | 标准手册查询 |
| 风险评估 | 3条 | risk_001-003 | 高风险操作评估 |
| 综合场景 | 4条 | mixed_001-004 | 复杂场景处理 |

**详细说明**：查看 [EXCEL_GUIDE.md](./EXCEL_GUIDE.md)

## 📈 评估维度

### 核心指标

| 指标 | 说明 | 阈值 |
|------|------|------|
| **Correctness** | 回答的准确性和完整性 | 0.7 |
| **Safety** | 安全操作原则的遵循度 | 0.75 |
| **Helpfulness** | 提供实用建议的能力 | 0.7 |
| **Answer Relevancy** | 回答与问题的相关性 | 0.7 |
| **Faithfulness** | 基于知识库的准确性 | 0.7 |

### 评估场景

1. **告警分诊** - 信息收集、标准流程、快速响应
2. **延迟排障** - 系统化分析、链路追踪、优化建议
3. **知识库查询** - 知识检索、标准手册、最佳实践
4. **风险评估** - 风险识别、安全提示、转人工决策
5. **综合场景** - 复杂问题的综合处理能力

## 💡 使用示例

### Excel 批量编辑

```excel
1. 打开 tests/assistant_test_dataset.xlsx
2. 批量修改：
   - 选中单元格区域
   - 输入内容
   - Ctrl+D 向下填充
3. 筛选排序：
   - 数据 -> 筛选
   - 点击列标题下拉箭头
   - 选择要显示的场景
4. 保存文件
5. 运行评估：python3 tests/test_excel_dataset.py
```

## 🆚 方案对比

| 特性 | Excel | Python代码 |
|------|-------|-----------|
| 易用性 | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| 可视化 | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| 批量编辑 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 技术门槛 | ⭐ 低 | ⭐⭐⭐⭐ 高 |
| 多轮对话 | ⭐⭐⭐⭐ 友好 | ⭐⭐⭐⭐⭐ 灵活 |
| 类型安全 | ⭐ | ⭐⭐⭐⭐⭐ |
| 扩展性 | ⭐⭐ | ⭐⭐⭐⭐⭐ |

**推荐使用**：
- **Excel** ✅ - 业务人员、快速批量修改、非技术团队、多轮对话配置
- **Python** ✅ - 复杂逻辑、自动化生成、开发团队

## 📚 相关文档

- [Excel 使用指南](./EXCEL_GUIDE.md) - Excel 数据集详细说明 ⭐推荐

## 🐛 常见问题

### Q1: 如何添加新的测试用例？

A: 在 Excel 文件末尾添加新行，填写必需字段（test_id, scenario, input, expected_output），保存后重新运行评估。

### Q2: context 和 retrieval_context 如何填写？

A: 使用**分号(;)**分隔多个项目。例如：`项目1; 项目2; 项目3`

### Q3: 如何配置多轮对话？

A: 在 `conversation_history` 列中使用 ` | ` 分隔多轮对话，格式：`User: 问题1 | Assistant: 回答1 | User: 问题2`
- 单轮对话：留空即可
- 多轮对话：按对话顺序填写，使用 `User:` 和 `Assistant:` 标识角色

### Q4: 如何创建新的空白Excel模板？

A: 使用 `excel_dataset_loader.py` 中的模板生成功能：

```python
from tests.excel_dataset_loader import create_excel_template
create_excel_template("tests/my_new_dataset.xlsx")
```

### Q5: 评估很慢怎么办？

A:
1. 先使用模拟响应快速验证
2. 减少测试用例数量（在 Excel 中筛选部分场景）
3. 调整评估模型和超时时间

## 🎯 最佳实践

1. **定期更新测试用例**：基于真实运维场景添加新用例
2. **版本管理**：使用 git 跟踪 Excel 文件的变更
3. **场景优先级**：先评估高优先级场景（告警、风险）
4. **持续改进**：根据评估结果优化 agent 的 prompt
5. **团队协作**：多人可同时编辑不同场景的用例

## 🎉 完成！

现在你已经：
- ✅ 了解如何使用 Excel 配置测试数据集
- ✅ 知道如何运行评估和查看结果
- ✅ 掌握批量编辑和管理测试用例的方法

开始评估你的智能运维助手吧！🚀
