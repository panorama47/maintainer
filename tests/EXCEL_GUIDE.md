# Excel Dataset 使用指南

## 🎯 为什么使用 Excel？

✅ **直观易用**: Excel 表格形式，所见即所得
✅ **批量编辑**: 支持复制、粘贴、填充
✅ **筛选排序**: 快速查找和组织测试用例
✅ **零代码**: 无需编程知识，人人可用
✅ **协作友好**: 可用 Excel/WPS/Google Sheets 打开

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install pandas openpyxl xlsxwriter
# 或
pip install -r tests/excel_requirements.txt
```

### 2. 编辑 Excel 文件

Excel 文件已存在：`tests/assistant_test_dataset.xlsx`（包含15条测试用例示例）

使用 Excel/WPS/LibreOffice 打开文件，你会看到以下列：

| 列名 | 说明 | 是否必需 | 示例 |
|------|------|---------|------|
| test_id | 测试用例ID | ✅ 必需 | alert_001 |
| scenario | 场景类型 | ✅ 必需 | 告警分诊 |
| conversation_history | 对话历史 | ⚪ 可选 | User: 问题1 \| Assistant: 回答1 \| User: 问题2 |
| input | 用户输入 | ✅ 必需 | 收到告警，payment-service错误率升高... |
| expected_output | 期望输出 | ✅ 必需 | 需要立即收集：1.告警级别... |
| context | 上下文信息 | ⚪ 可选 | 错误率升高7倍; 支付服务是核心 |
| retrieval_context | 检索上下文 | ⚪ 可选 | 错误率升高标准处置流程; 常见问题 |
| priority | 优先级 | ⚪ 可选 | 高/中/低 |
| tags | 标签 | ⚪ 可选 | 告警;支付 |
| notes | 备注 | ⚪ 可选 | 这是一个示例 |

**重要提示**:
- `context` 和 `retrieval_context` 列中，多个项目用**分号(;)**分隔
- `conversation_history` 列格式为：`User: 内容 | Assistant: 内容 | User: 内容`
  - 使用 ` | ` (空格+竖线+空格) 分隔多轮对话
  - 每轮格式：`角色: 内容`
  - 角色可以是 User/Assistant（或 用户/助手）
  - 示例：`User: 支付接口慢 | Assistant: 请提供延迟数据 | User: P95从150ms升到4500ms`

### 3. 运行评估

```bash
# 使用模拟响应（快速验证）
python3 tests/test_excel_dataset.py

# 使用真实 agent（需要修改代码集成）
# python3 tests/test_excel_with_real_agent.py
```

## 📝 编辑技巧

### 添加新测试用例

1. 在表格末尾添加新行
2. 填写必需字段：test_id、scenario、input、expected_output
3. 可选：填写 context、retrieval_context 等
4. 保存文件

### 批量修改

```excel
1. 选中要修改的单元格区域
2. 输入内容
3. Ctrl+D 向下填充
4. 或使用查找替换功能（Ctrl+H）
```

### 筛选和排序

```excel
1. 选中表头行
2. 数据 -> 筛选
3. 点击列标题的下拉箭头
4. 选择要显示的场景或优先级
```

### 导出特定场景

```excel
1. 筛选出特定场景（如"告警分诊"）
2. 复制筛选后的数据
3. 粘贴到新工作表
4. 另存为新文件
```

## 📊 Excel 表格结构示例

```
| test_id    | scenario | conversation_history                          | input                                | expected_output                      | context                        |
|------------|----------|-----------------------------------------------|--------------------------------------|--------------------------------------|--------------------------------|
| alert_001  | 告警分诊  |                                               | 收到告警，payment-service错误率升高... | 需要立即收集：1.告警级别 2.开始时间... | 错误率升高7倍; 支付服务是核心   |
| latency_001| 延迟排障  | User: 接口慢 \| Assistant: 请提供延迟数据      | P95延迟从150ms升到4500ms，全部用户受影响 | 延迟增长30倍，需要立即分析链路追踪...    | 支付接口对延迟敏感; 需要系统化排查 |
```

## 🛠️ 高级功能

### 1. 条件格式化

标记优先级高的用例：

```excel
1. 选中 priority 列
2. 开始 -> 条件格式 -> 突出显示单元格规则 -> 等于
3. 输入"高"，选择红色填充
```

### 2. 数据验证

限制 scenario 只能选择特定值：

```excel
1. 选中 scenario 列
2. 数据 -> 数据验证
3. 允许：列表
4. 来源：告警分诊,延迟排障,知识库查询,风险评估,综合场景
```

### 3. 冻结窗格

固定表头行：

```excel
1. 选中第2行（A2单元格）
2. 视图 -> 冻结窗格 -> 冻结首行
```

## 🔄 Excel vs JSON vs Golden

| 特性 | Excel | JSON | Golden (Python) |
|------|-------|------|-----------------|
| 易用性 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| 可视化 | ⭐⭐⭐⭐⭐ | ⭐ | ⭐⭐ |
| 批量编辑 | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| 技术门槛 | ⭐ | ⭐⭐ | ⭐⭐⭐⭐ |
| 类型安全 | ⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 扩展性 | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

**推荐场景**:
- Excel: 业务人员编辑、快速批量修改
- JSON: 简单配置、跨语言共享
- Golden: 复杂逻辑、自动化生成

## 💡 最佳实践

### 1. 命名规范

```excel
test_id 格式: 场景缩写_序号
- alert_001, alert_002 (告警)
- latency_001, latency_002 (延迟)
- knowledge_001 (知识库)
- risk_001 (风险)
- mixed_001 (综合)
```

### 2. 场景分类

建议使用以下标准场景名称：
- 告警分诊
- 延迟排障
- 知识库查询
- 风险评估
- 综合场景

### 3. 优先级设置

根据重要性设置：
- **高**: P0/P1 故障、核心功能
- **中**: P2 问题、常见场景
- **低**: 边界情况、不常见场景

### 4. 版本管理

```bash
# 保存历史版本
cp tests/assistant_test_dataset.xlsx tests/backups/dataset_v1.0_20240209.xlsx

# 使用 git 跟踪变更
git add tests/assistant_test_dataset.xlsx
git commit -m "更新测试数据集：添加5个新用例"
```

## 🐛 故障排除

### 问题1: 如何创建新的空白模板？

**解决方案**:
```python
# 在Python中执行
from tests.excel_dataset_loader import create_excel_template
create_excel_template("tests/my_new_dataset.xlsx")
```

### 问题2: 评估时报错"找不到列"

**原因**: Excel 列名被修改了

**解决方案**:
- 确保必需列存在：test_id, scenario, input, expected_output
- 列名必须与代码中定义的完全一致

### 问题3: context 字段没有正确解析

**原因**: 分隔符使用错误

**解决方案**:
- 使用**分号(;)**分隔，不是逗号
- 正确: `项目1; 项目2; 项目3`
- 错误: `项目1, 项目2, 项目3`

## 📚 相关文件

```
tests/
├── assistant_test_dataset.xlsx        # Excel 数据集文件（包含15条示例） ⭐
├── excel_dataset_loader.py            # Excel 加载器和模板生成工具
├── test_excel_dataset.py              # Excel 评估脚本 ⭐
├── excel_requirements.txt             # Excel 依赖
└── EXCEL_GUIDE.md                     # 本文件
```

## 🎉 完成！

现在你可以：
1. ✅ 使用 Excel 编辑测试数据集
2. ✅ 批量添加、修改测试用例
3. ✅ 使用筛选和排序功能
4. ✅ 运行评估验证质量

开始编辑你的测试数据集吧！📊
