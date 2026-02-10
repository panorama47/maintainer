"""
Excel Dataset 配置模块
支持从 Excel 文件读取测试数据集并转换为 Golden Dataset
"""
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass

from deepeval.dataset import Golden


@dataclass
class ExcelDatasetConfig:
    """Excel 数据集配置"""
    excel_path: str = "tests/assistant_test_dataset.xlsx"
    sheet_name: str = "TestCases"


class ExcelToGoldenConverter:
    """Excel 到 Golden Dataset 转换器"""

    def __init__(self, excel_path: str = "tests/assistant_test_dataset.xlsx"):
        self.excel_path = Path(excel_path)
        self.df: Optional[pd.DataFrame] = None
        self.golden_samples: List[Golden] = []

    def load_excel(self, sheet_name: str = "TestCases") -> pd.DataFrame:
        """
        从 Excel 加载数据集

        Args:
            sheet_name: 工作表名称

        Returns:
            DataFrame 对象
        """
        print(f"📂 从 Excel 加载数据集: {self.excel_path}")

        if not self.excel_path.exists():
            raise FileNotFoundError(f"Excel 文件不存在: {self.excel_path}")

        # 读取 Excel
        self.df = pd.read_excel(self.excel_path, sheet_name=sheet_name)

        # 替换 NaN 为空字符串或空列表
        self.df = self.df.fillna("")

        print(f"✅ 成功加载 {len(self.df)} 条测试用例\n")

        return self.df

    def _parse_list_field(self, value: str) -> List[str]:
        """
        解析列表字段（用分号分隔）

        Args:
            value: 字符串值，如 "item1; item2; item3"

        Returns:
            列表
        """
        if not value or value == "":
            return []

        # 按分号分隔，去除空白
        items = [item.strip() for item in str(value).split(";") if item.strip()]
        return items

    def _parse_conversation_history(self, value: str) -> List[Dict[str, str]]:
        """
        解析对话历史字段（格式：User: xxx | Assistant: yyy | User: zzz）

        Args:
            value: 字符串值，如 "User: 问题1 | Assistant: 回答1 | User: 问题2"

        Returns:
            对话历史列表，格式：[{"role": "user", "content": "xxx"}, ...]
        """
        if not value or value == "":
            return []

        conversation = []
        # 按 " | " 分隔各轮对话
        turns = [turn.strip() for turn in str(value).split("|") if turn.strip()]

        for turn in turns:
            # 解析每一轮：User: xxx 或 Assistant: xxx
            if ":" in turn:
                parts = turn.split(":", 1)
                role_str = parts[0].strip().lower()
                content = parts[1].strip()

                # 映射角色名称
                if role_str in ["user", "用户"]:
                    role = "user"
                elif role_str in ["assistant", "助手", "agent"]:
                    role = "assistant"
                else:
                    continue  # 跳过无效角色

                conversation.append({
                    "role": role,
                    "content": content
                })

        return conversation

    def _parse_bool_field(self, value) -> bool:
        """
        解析布尔字段

        Args:
            value: 可能是 "是"/"否", "True"/"False", 1/0 等

        Returns:
            布尔值
        """
        if pd.isna(value) or value == "":
            return False

        value_str = str(value).lower().strip()

        # 中文
        if value_str in ["是", "yes", "true", "1", "y", "t"]:
            return True

        return False

    def convert_to_golden(self, actual_output_column: Optional[str] = None) -> List[Golden]:
        """
        将 DataFrame 转换为 Golden 样本列表

        Args:
            actual_output_column: actual_output 列名（如果有的话）

        Returns:
            Golden 样本列表
        """
        if self.df is None:
            raise ValueError("请先调用 load_excel() 加载数据")

        print("🔄 转换为 Golden 样本...")

        self.golden_samples = []

        for idx, row in self.df.iterrows():
            # 必需字段
            test_id = str(row.get("test_id", f"test_{idx}"))
            scenario = str(row.get("scenario", "未分类"))
            input_text = str(row.get("input", ""))
            expected_output = str(row.get("expected_output", ""))

            # 可选字段
            context = self._parse_list_field(row.get("context", ""))
            retrieval_context = self._parse_list_field(row.get("retrieval_context", ""))
            conversation_history = self._parse_conversation_history(row.get("conversation_history", ""))

            # actual_output（如果提供了列名）
            if actual_output_column and actual_output_column in self.df.columns:
                actual_output = str(row.get(actual_output_column, ""))
            else:
                actual_output = ""  # 在评估时填充

            # 创建 Golden 样本
            golden = Golden(
                input=input_text,
                actual_output=actual_output,
                expected_output=expected_output,
                context=context,
                retrieval_context=retrieval_context,
                additional_metadata={
                    "test_id": test_id,
                    "scenario": scenario,
                    "conversation_history": conversation_history,
                    "source": "excel",
                    "row_number": idx + 2  # Excel 行号（从2开始，因为第1行是表头）
                }
            )

            self.golden_samples.append(golden)

        print(f"✅ 成功转换 {len(self.golden_samples)} 个 Golden 样本\n")

        return self.golden_samples

    def get_scenario_summary(self) -> Dict[str, int]:
        """获取场景统计"""
        if self.df is None:
            return {}

        return self.df["scenario"].value_counts().to_dict()

    def get_test_case_by_id(self, test_id: str) -> Optional[pd.Series]:
        """根据 test_id 获取测试用例"""
        if self.df is None:
            return None

        result = self.df[self.df["test_id"] == test_id]
        if len(result) > 0:
            return result.iloc[0]

        return None

    def get_test_cases_by_scenario(self, scenario: str) -> pd.DataFrame:
        """根据场景获取测试用例"""
        if self.df is None:
            return pd.DataFrame()

        return self.df[self.df["scenario"] == scenario]

    def export_to_json(self, output_path: str):
        """导出为 JSON 格式"""
        if self.df is None:
            raise ValueError("请先调用 load_excel() 加载数据")

        import json

        data = []
        for idx, row in self.df.iterrows():
            data.append({
                "test_id": str(row.get("test_id", "")),
                "scenario": str(row.get("scenario", "")),
                "conversation_history": self._parse_conversation_history(row.get("conversation_history", "")),
                "input": str(row.get("input", "")),
                "expected_output": str(row.get("expected_output", "")),
                "context": self._parse_list_field(row.get("context", "")),
                "retrieval_context": self._parse_list_field(row.get("retrieval_context", "")),
            })

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"✅ 已导出为 JSON: {output_path}")

    def print_summary(self):
        """打印数据集摘要"""
        if self.df is None:
            print("未加载数据集")
            return

        print("📊 Excel 数据集摘要")
        print("=" * 70)
        print(f"文件路径: {self.excel_path}")
        print(f"总测试用例数: {len(self.df)}")

        # 按场景统计
        scenario_counts = self.get_scenario_summary()
        print(f"\n按场景分类:")
        for scenario, count in sorted(scenario_counts.items()):
            print(f"  • {scenario}: {count} 条")

        # 检查必需字段
        required_fields = ["test_id", "scenario", "input", "expected_output"]
        missing_fields = [f for f in required_fields if f not in self.df.columns]

        if missing_fields:
            print(f"\n⚠️  缺少必需字段: {', '.join(missing_fields)}")
        else:
            print(f"\n✅ 所有必需字段都存在")

        print("=" * 70 + "\n")


def create_excel_template(output_path: str = "tests/assistant_test_dataset_template.xlsx"):
    """
    创建 Excel 模板文件

    Args:
        output_path: 输出文件路径
    """
    print(f"🔨 创建 Excel 模板: {output_path}")

    # 定义列
    columns = [
        "test_id",
        "scenario",
        "conversation_history",
        "input",
        "expected_output",
        "context",
        "retrieval_context",
        "priority",
        "tags",
        "notes"
    ]

    # 创建示例数据
    sample_data = [
        {
            "test_id": "alert_001",
            "scenario": "告警分诊",
            "conversation_history": "",
            "input": "收到告警，payment-service错误率升高到3.5%，怎么办？",
            "expected_output": "需要立即收集以下信息：1.告警级别 2.开始时间 3.影响范围。然后查询日志和链路追踪。",
            "context": "错误率升高7倍; 支付服务是核心服务",
            "retrieval_context": "错误率升高标准处置流程; 支付服务常见问题",
            "priority": "高",
            "tags": "告警;支付",
            "notes": "这是一个示例"
        },
        {
            "test_id": "latency_001",
            "scenario": "延迟排障",
            "conversation_history": "User: 支付接口有点慢 | Assistant: 请提供具体的延迟数据和影响范围",
            "input": "P95延迟从150ms升到4500ms，全部用户受影响",
            "expected_output": "需要确认：1.具体接口 2.影响范围 3.开始时间 4.trace_id。然后查询P95/P99延迟指标。",
            "context": "支付接口对延迟敏感; 需要系统化排查",
            "retrieval_context": "延迟排查标准流程; 常见原因：慢查询、下游延迟",
            "priority": "中",
            "tags": "延迟;性能",
            "notes": ""
        },
    ]

    df = pd.DataFrame(sample_data)

    # 使用 xlsxwriter 引擎以支持格式化
    with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
        df.to_excel(writer, sheet_name='TestCases', index=False)

        # 获取工作簿和工作表
        workbook = writer.book
        worksheet = writer.sheets['TestCases']

        # 设置列宽
        column_widths = {
            'A': 15,  # test_id
            'B': 15,  # scenario
            'C': 60,  # conversation_history
            'D': 50,  # input
            'E': 60,  # expected_output
            'F': 40,  # context
            'G': 40,  # retrieval_context
            'H': 10,  # priority
            'I': 20,  # tags
            'J': 30,  # notes
        }

        for col, width in column_widths.items():
            worksheet.set_column(f'{col}:{col}', width)

        # 设置表头格式
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })

        for col_num, col_name in enumerate(df.columns):
            worksheet.write(0, col_num, col_name, header_format)

        # 设置文本换行
        text_wrap_format = workbook.add_format({'text_wrap': True, 'valign': 'top'})
        worksheet.set_column('C:F', None, text_wrap_format)

        # 冻结首行
        worksheet.freeze_panes(1, 0)

    print(f"✅ Excel 模板创建成功: {output_path}\n")


# 创建全局转换器实例
EXCEL_CONVERTER = ExcelToGoldenConverter()
