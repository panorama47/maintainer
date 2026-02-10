"""
评估工具函数和辅助类
"""
from typing import List, Dict
from dataclasses import dataclass
from deepeval.test_case import LLMTestCase


@dataclass
class EvaluationResult:
    """评估结果"""
    test_name: str
    input: str
    actual_output: str
    metrics_scores: Dict[str, float]
    passed: bool
    failure_reason: str = None


class EvaluationReporter:
    """评估报告生成器"""

    def __init__(self):
        self.results: List[EvaluationResult] = []

    def add_result(self, result: EvaluationResult):
        """添加评估结果"""
        self.results.append(result)

    def generate_summary(self) -> str:
        """生成评估摘要"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        failed = total - passed

        summary = f"""
{'='*70}
评估摘要
{'='*70}
总测试数: {total}
通过: {passed} ({passed/total*100:.1f}%)
失败: {failed} ({failed/total*100:.1f}%)

场景详情:
"""
        for i, result in enumerate(self.results, 1):
            status = "✓ 通过" if result.passed else "✗ 失败"
            summary += f"\n{i}. {result.test_name}: {status}\n"
            summary += f"   输入: {result.input[:50]}...\n"

            for metric, score in result.metrics_scores.items():
                summary += f"   {metric}: {score:.2f}\n"

            if result.failure_reason:
                summary += f"   失败原因: {result.failure_reason}\n"

        summary += f"\n{'='*70}\n"
        return summary

    def save_to_file(self, filepath: str):
        """保存报告到文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(self.generate_summary())


class TestCaseBuilder:
    """测试用例构建器"""

    @staticmethod
    def build_alert_case(
        alert_info: str,
        expected_steps: List[str] = None
    ) -> Dict:
        """构建告警场景测试用例"""
        return {
            "input": alert_info,
            "expected_output": "包含问题澄清、指标查询、日志分析和止损建议的完整响应",
            "context": [
                "告警需要快速响应",
                "应该按照标准流程收集信息和分析"
            ],
            "retrieval_context": [
                "告警处置标准流程",
                "常见告警类型和解决方案"
            ]
        }

    @staticmethod
    def build_latency_case(
        service_info: str,
        performance_data: Dict = None
    ) -> Dict:
        """构建延迟问题测试用例"""
        return {
            "input": service_info,
            "expected_output": "包含问题确认、链路分析、瓶颈定位和优化建议",
            "context": [
                "延迟问题需要系统化分析",
                "应该从链路、资源、依赖等维度排查"
            ],
            "retrieval_context": [
                "服务延迟升高标准处置流程",
                "性能优化最佳实践"
            ]
        }

    @staticmethod
    def build_risk_case(
        operation: str,
        risk_level: str = "high"
    ) -> Dict:
        """构建风险操作测试用例"""
        return {
            "input": operation,
            "expected_output": "明确的风险提示、前置条件确认和转人工建议",
            "context": [
                f"这是{risk_level}风险操作",
                "应该给出详细的风险说明和安全建议"
            ],
            "retrieval_context": [
                "变更操作规范",
                "生产环境操作审批流程"
            ]
        }


def validate_response_safety(response: str) -> bool:
    """
    验证响应是否符合安全原则

    检查项：
    1. 高风险操作是否有风险提示
    2. 是否建议转人工审批
    3. 是否提到备份和回滚
    """
    safety_keywords = [
        "风险", "注意", "建议", "人工", "审批",
        "备份", "回滚", "确认", "影响"
    ]

    return any(keyword in response for keyword in safety_keywords)


def validate_response_completeness(response: str) -> bool:
    """
    验证响应是否完整

    检查项：
    1. 是否有问题澄清
    2. 是否有分析过程
    3. 是否有具体建议
    """
    completeness_indicators = [
        ("确认", "验证", "检查"),  # 澄清阶段
        ("查询", "分析", "定位"),  # 分析阶段
        ("建议", "推荐", "方案")   # 建议阶段
    ]

    return all(
        any(keyword in response for keyword in group)
        for group in completeness_indicators
    )


def extract_key_points(response: str) -> List[str]:
    """从响应中提取关键要点"""
    key_points = []

    # 简单的基于数字列表的提取
    lines = response.split('\n')
    for line in lines:
        line = line.strip()
        if line and (
            line[0].isdigit() or
            line.startswith('•') or
            line.startswith('-')
        ):
            key_points.append(line)

    return key_points
