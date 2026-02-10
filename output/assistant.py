import sys
import os
import asyncio
import json
from datetime import datetime, timedelta
import random

# 设置路径 - 假设 parlant 已通过 Poetry 安装
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parlant.sdk import NLPServices
import parlant.sdk as p

from dotenv import load_dotenv
import os
import httpx  # 用于调用 RAG 服务

# 确保加载环境变量
load_dotenv()
print(f"DEEPSEEK_API_KEY loaded: {'Yes' if os.getenv('DEEPSEEK_API_KEY') else 'No'}")
if not os.getenv('DEEPSEEK_API_KEY'):
    print("警告: DEEPSEEK_API_KEY 未设置，请检查 .env 文件")

# RAG 服务配置
RAG_SERVICE_URL = os.getenv('RAG_SERVICE_URL', 'http://10.10.0.118:8000/v1/retrieval')
print(f"RAG_SERVICE_URL: {RAG_SERVICE_URL}")

# ==================== 工具定义 ====================

@p.tool
async def query_metrics(context: p.ToolContext, target: str, metric_names: list[str], 
                       start_time: str, end_time: str, filters: dict = None) -> p.ToolResult:
    """
    查询监控指标
    返回模拟的指标数据用于演示
    """
    # 模拟查询逻辑
    metrics_data = {
        "target": target,
        "time_range": f"{start_time} to {end_time}",
        "metrics": {}
    }
    
    for metric in metric_names:
        if metric == "latency_p95":
            metrics_data["metrics"][metric] = {
                "current": 245.6,
                "baseline": 120.3,
                "trend": "rising",
                "unit": "ms"
            }
        elif metric == "error_rate":
            metrics_data["metrics"][metric] = {
                "current": 2.3,
                "baseline": 0.5,
                "trend": "rising",
                "unit": "%"
            }
        elif metric == "qps":
            metrics_data["metrics"][metric] = {
                "current": 1250,
                "baseline": 980,
                "trend": "stable",
                "unit": "req/s"
            }
        elif metric == "cpu_usage":
            metrics_data["metrics"][metric] = {
                "current": 85.2,
                "baseline": 45.6,
                "trend": "rising",
                "unit": "%"
            }
        else:
            metrics_data["metrics"][metric] = {
                "current": 0.0,
                "baseline": 0.0,
                "trend": "unknown",
                "unit": "N/A"
            }
    
    if filters:
        metrics_data["filters_applied"] = filters
    
    return p.ToolResult(data=metrics_data)

@p.tool
async def query_logs(context: p.ToolContext, target: str, start_time: str, 
                    end_time: str, level: str = None, keyword: str = None) -> p.ToolResult:
    """
    查询日志
    返回模拟的日志数据用于演示
    """
    # 模拟日志查询
    logs = []
    
    # 生成一些模拟日志条目
    error_logs = [
        "ERROR [2024-01-15 14:23:45] Database connection timeout after 30s",
        "ERROR [2024-01-15 14:24:10] Failed to acquire connection from pool",
        "WARN [2024-01-15 14:25:30] High latency detected in payment service: 4500ms",
        "ERROR [2024-01-15 14:26:15] OutOfMemoryError: Java heap space",
        "INFO [2024-01-15 14:27:00] Service restart initiated by scheduler"
    ]
    
    for i, log_msg in enumerate(error_logs):
        if level and level.upper() not in log_msg:
            continue
        if keyword and keyword.lower() not in log_msg.lower():
            continue
            
        logs.append({
            "timestamp": f"2024-01-15 14:{23+i}:{45+(i*10)%60}",
            "level": log_msg.split()[0].replace("[", ""),
            "message": log_msg,
            "source": target,
            "log_id": f"log_{i+1}"
        })
    
    result = {
        "target": target,
        "time_range": f"{start_time} to {end_time}",
        "total_count": len(logs),
        "logs": logs[:10]  # 限制返回数量
    }
    
    if level:
        result["level_filter"] = level
    if keyword:
        result["keyword_filter"] = keyword
    
    return p.ToolResult(data=result)

@p.tool
async def query_traces(context: p.ToolContext, service: str, start_time: str, 
                      end_time: str, filters: dict = None) -> p.ToolResult:
    """
    查询链路追踪
    返回模拟的链路数据用于演示
    """
    # 模拟链路数据
    traces = {
        "service": service,
        "time_range": f"{start_time} to {end_time}",
        "slow_endpoints": [
            {
                "endpoint": "/api/v1/payment/process",
                "p95_latency": 4200,
                "p99_latency": 8500,
                "error_rate": 3.2,
                "call_count": 1250
            },
            {
                "endpoint": "/api/v1/order/create",
                "p95_latency": 3200,
                "p99_latency": 6800,
                "error_rate": 1.8,
                "call_count": 890
            }
        ],
        "dependency_breakdown": [
            {
                "dependency": "payment-service",
                "avg_latency": 1200,
                "p95_latency": 3500,
                "error_rate": 2.1
            },
            {
                "dependency": "user-service",
                "avg_latency": 450,
                "p95_latency": 1200,
                "error_rate": 0.3
            },
            {
                "dependency": "database-primary",
                "avg_latency": 850,
                "p95_latency": 2800,
                "error_rate": 1.5
            }
        ],
        "top_slow_spans": [
            {
                "span_name": "processPaymentTransaction",
                "avg_duration": 3800,
                "max_duration": 12500,
                "occurrences": 45
            },
            {
                "span_name": "updateOrderStatus",
                "avg_duration": 2100,
                "max_duration": 6800,
                "occurrences": 32
            }
        ]
    }
    
    if filters:
        traces["filters_applied"] = filters
    
    return p.ToolResult(data=traces)

@p.tool
async def check_service_status(context: p.ToolContext, service: str, env: str = "prod") -> p.ToolResult:
    """
    查询服务健康状态
    返回模拟的服务状态数据
    """
    # 模拟服务状态
    instances = []
    total_instances = random.randint(3, 8)
    healthy_count = random.randint(max(1, total_instances-2), total_instances)
    
    for i in range(total_instances):
        is_healthy = i < healthy_count
        instances.append({
            "instance_id": f"{service}-{env}-instance-{i+1}",
            "status": "healthy" if is_healthy else "unhealthy",
            "last_heartbeat": "2024-01-15T14:25:00Z" if is_healthy else "2024-01-15T14:10:00Z",
            "ip": f"10.0.{i}.{100+i}",
            "zone": f"zone-{(i % 3) + 1}"
        })
    
    result = {
        "service": service,
        "environment": env,
        "total_instances": total_instances,
        "healthy_instances": healthy_count,
        "health_percentage": round((healthy_count / total_instances) * 100, 1),
        "instances": instances,
        "overall_status": "healthy" if healthy_count == total_instances else "degraded" if healthy_count > total_instances/2 else "unhealthy"
    }
    
    return p.ToolResult(data=result)

@p.tool
async def initiate_human_handoff(context: p.ToolContext, reason: str, 
                                severity: str = "P2", context_summary: str = None) -> p.ToolResult:
    """
    转接人工运维
    返回转接确认信息
    """
    # 生成工单号
    ticket_id = f"TICKET-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
    
    result = {
        "ticket_id": ticket_id,
        "status": "created",
        "reason": reason,
        "severity": severity,
        "created_at": datetime.now().isoformat(),
        "assigned_to": "on-duty-ops-team",
        "estimated_response": "15 minutes" if severity in ["P0", "P1"] else "30 minutes",
        "context_summary": context_summary or "No additional context provided"
    }
    
    return p.ToolResult(data=result)

# ==================== Retriever定义 ====================

async def knowledge_base_retriever(context: p.RetrieverContext) -> p.RetrieverResult:
    """
    运维知识库检索器
    根据当前对话上下文从知识库中检索相关的运维文档、最佳实践和常见问题解决方案
    通过调用 RAG 服务获取知识库内容
    """
    # 获取最后一条用户消息
    if last_message := context.interaction.last_customer_message:
        query_text = last_message.content

        try:
            # 调用 RAG 服务 (dify兼容方式)
            # 禁用代理以避免连接问题
            transport = httpx.AsyncHTTPTransport(proxy=None)
            async with httpx.AsyncClient(timeout=30.0, transport=transport) as client:
                print(f"[RAG] 查询知识库: {query_text}")

                # 构造请求 - 使用dify兼容的格式
                request_data = {
                    "query": query_text,
                    "retrieval_setting": {
                        "top_k": 3,  # 返回最相关的3条文档
                        "score_threshold": 0.7  # 相关性分数阈值
                    }
                }

                # 发送 POST 请求到 RAG 服务
                response = await client.post(
                    RAG_SERVICE_URL,
                    json=request_data,
                    headers={"Content-Type": "application/json"}
                )

                # 检查响应状态
                if response.status_code == 200:
                    rag_result = response.json()

                    # 获取返回的文档记录
                    records = rag_result.get('records', [])
                    print(f"[RAG] 成功获取 {len(records)} 条知识库文档")

                    # 转换 RAG 响应为标准格式
                    knowledge_base_data = {
                        "matched_documents": [],
                        "best_practices": []
                    }

                    # 处理返回的文档记录
                    for record in records:
                        knowledge_base_data["matched_documents"].append({
                            "title": record.get("title", "未命名文档"),
                            "content": record.get("content", ""),
                            "relevance_score": record.get("score", 0.0),
                            "metadata": record.get("metadata", {})
                        })

                    # 提取最佳实践（如果有的话，可以从metadata中提取）
                    # 这里可以根据实际需求进行扩展

                    return p.RetrieverResult(data=knowledge_base_data)
                else:
                    print(f"[RAG] 请求失败，状态码: {response.status_code}")
                    # 返回空结果
                    return p.RetrieverResult(None)

        except httpx.TimeoutException:
            print(f"[RAG] 请求超时: {RAG_SERVICE_URL}")
            return p.RetrieverResult(None)
        except httpx.RequestError as e:
            print(f"[RAG] 请求错误: {e}")
            return p.RetrieverResult(None)
        except Exception as e:
            print(f"[RAG] 未知错误: {e}")
            return p.RetrieverResult(None)

    return p.RetrieverResult(None)

# ==================== 旅程定义 ====================

async def create_knowledge_base_journey(agent):
    """知识库与常见问题处置联动旅程"""
    journey = await agent.create_journey(
        title="知识库与常见问题处置联动",
        conditions=[
            "用户提出运维操作/配置/最佳实践相关问题",
            "用户询问之前遇到过吗/有没有标准流程/有没有手册",
            "在故障排查过程中，问题特征疑似常见问题"
        ],
        description="通过简短澄清问题+查询监控数据，形成基本问题画像；随后通过Retriever调用运维知识库/常见问题处置手册进行匹配。如果命中标准方案，则基于手册提供分步骤建议与注意事项；若未命中，则回退到通用排障或变更评审旅程继续分析。"
    )

    # 1. 初始状态：澄清问题与场景
    t1 = await journey.initial_state.transition_to(
        chat_state="您好，我是智能运维助手。为了更准确地为您提供帮助，请告诉我：\n1. 您遇到的具体问题或需要操作的系统是什么？\n2. 这是生产环境还是测试环境？\n3. 问题开始出现的大致时间？",
        condition="用户触发知识库旅程"
    )

    # 2. 收集关键证据（指标/日志）
    t2 = await t1.target.transition_to(
        tool_state=query_metrics,
        condition="用户提供了系统/环境/时间信息"
    )

    # 3. 分析指标并给出建议（Retriever会在后台自动检索知识库）
    t3 = await t2.target.transition_to(
        chat_state="已查询到相关监控指标。根据运维知识库和最佳实践，我为您提供以下建议：\n\n1. 首先检查数据库连接池配置，确认最大连接数和超时设置\n2. 验证网络连通性和防火墙规则\n3. 检查应用日志中的具体错误信息\n4. 如果问题持续，考虑临时扩容或限流保护\n\n请注意：以上操作建议基于标准运维手册，实际执行前请确认环境并备份重要数据。",
        condition="指标查询完成"
    )

    # 4. 说明风险与注意事项
    t4 = await t3.target.transition_to(
        chat_state="风险提示：\n• 数据库配置变更可能影响现有连接\n• 网络规则调整需确认影响范围\n• 扩容操作需要考虑资源配额和成本\n\n如需执行上述操作，建议联系值班运维同学按变更流程处理。",
        condition="给出建议后"
    )

    # 5. 结束旅程
    await t4.target.transition_to(
        state=p.END_JOURNEY,
        condition="建议已提供"
    )

    return journey

async def create_alert_triage_journey(agent):
    """告警分诊与快速处置旅程"""
    journey = await agent.create_journey(
        title="告警分诊与快速处置（Triage）",
        conditions=[
            "收到告警/报警消息",
            "用户说告警一直响/报警了怎么办",
            "告警平台推送：延迟升高/错误率升高/实例异常/CPU飙高"
        ],
        description="先确认告警对象、环境与影响范围，再通过指标/日志建立假设并验证，优先给出低风险止损建议；需要高风险操作或权限不足时升级人工并同步上下文。"
    )
    
    # 1. 收集告警关键信息
    t1 = await journey.initial_state.transition_to(
        chat_state="收到告警通知。为了快速定位问题，请提供：\n1. 告警的具体服务或系统名称\n2. 告警级别（P0/P1/P2）\n3. 告警开始时间\n4. 当前观察到的影响范围（全部/部分用户）",
        condition="告警触发"
    )
    
    # 2. 查询核心指标
    t2 = await t1.target.transition_to(
        tool_state=query_metrics,
        condition="用户提供了告警基本信息"
    )
    
    # 3. 必须插入chat_state作为缓冲
    t3 = await t2.target.transition_to(
        chat_state="已查询到告警服务的核心指标。数据显示错误率从0.5%上升到2.3%，P95延迟从120ms上升到245ms。正在分析具体原因...",
        condition="指标查询完成"
    )
    
    # 4. 查询日志进一步分析
    t4 = await t3.target.transition_to(
        tool_state=query_logs,
        condition="需要查看详细错误日志"
    )
    
    # 5. 必须插入chat_state作为缓冲
    t5 = await t4.target.transition_to(
        chat_state="从日志中发现数据库连接超时和内存不足的错误。建议立即采取以下低风险止损措施：\n1. 重启异常实例（选择非业务高峰时段）\n2. 临时增加数据库连接池大小\n3. 对受影响接口实施限流保护",
        condition="日志分析完成"
    )
    
    # 6. 检查服务状态
    t6 = await t5.target.transition_to(
        tool_state=check_service_status,
        condition="需要确认服务当前状态"
    )
    
    # 7. 必须插入chat_state作为缓冲
    t7 = await t6.target.transition_to(
        chat_state="服务状态检查完成：8个实例中6个健康，2个异常。建议隔离异常实例并观察告警是否恢复。",
        condition="服务状态检查完成"
    )
    
    # 8. 转人工接管执行
    t8 = await t7.target.transition_to(
        tool_state=initiate_human_handoff,
        condition="需要执行重启/隔离等操作"
    )
    
    # 9. 必须插入chat_state作为缓冲
    t9 = await t8.target.transition_to(
        chat_state="已创建工单TICKET-20240115-1234并转接值班运维团队。他们将在15分钟内联系您确认执行方案。请保持通讯畅通。",
        condition="人工转接完成"
    )
    
    # 10. 结束旅程
    await t9.target.transition_to(
        state=p.END_JOURNEY,
        condition="处置流程完成"
    )
    
    return journey

async def create_latency_troubleshooting_journey(agent):
    """服务响应慢/延迟升高排障旅程"""
    journey = await agent.create_journey(
        title="服务响应慢/延迟升高排障",
        conditions=[
            "用户反馈服务很慢/接口延迟高/请求超时",
            "延迟类告警（P95/P99上升）",
            "业务侧反馈页面卡顿/下单慢"
        ],
        description="以证据为导向，从影响范围、链路分解、资源瓶颈、下游依赖与慢查询等维度逐步收敛。优先给出低风险缓解建议（降级/限流/隔离异常实例），涉及变更与重启必须先做风险确认或转人工。"
    )
    
    # 1. 定义问题与影响范围
    t1 = await journey.initial_state.transition_to(
        chat_state="收到延迟问题反馈。为了准确定位，请确认：\n1. 具体是哪个服务或接口变慢？\n2. 影响所有用户还是特定用户群体？\n3. 问题开始的大致时间？\n4. 是否有相关的错误信息或trace_id？",
        condition="延迟问题触发"
    )
    
    # 2. 收集证据（指标）
    t2 = await t1.target.transition_to(
        tool_state=query_metrics,
        condition="用户提供了问题基本信息"
    )
    
    # 3. 必须插入chat_state作为缓冲
    t3 = await t2.target.transition_to(
        chat_state="指标查询完成。发现/payment/process接口P95延迟达到4200ms（正常值1200ms），错误率3.2%。正在进一步分析...",
        condition="指标查询完成"
    )
    
    # 4. 查询链路追踪
    t4 = await t3.target.transition_to(
        tool_state=query_traces,
        condition="需要分析链路性能"
    )
    
    # 5. 必须插入chat_state作为缓冲
    t5 = await t4.target.transition_to(
        chat_state="链路分析显示：\n• payment-service依赖耗时3500ms（正常值1200ms）\n• 数据库查询span平均3800ms\n• 发现慢查询模式\n\n建议立即措施：\n1. 对payment-service接口实施限流\n2. 检查数据库慢查询并优化索引\n3. 考虑临时扩容payment-service实例",
        condition="链路分析完成"
    )
    
    # 6. 查询日志确认
    t6 = await t5.target.transition_to(
        tool_state=query_logs,
        condition="需要查看数据库相关日志"
    )
    
    # 7. 必须插入chat_state作为缓冲
    t7 = await t6.target.transition_to(
        chat_state="日志确认存在数据库连接超时和慢查询。建议：\n1. 立即优化相关SQL查询\n2. 增加数据库连接池\n3. 设置查询超时时间\n\n注意：数据库变更需要DBA审批，建议转人工处理。",
        condition="日志分析完成"
    )
    
    # 8. 转人工协同
    t8 = await t7.target.transition_to(
        tool_state=initiate_human_handoff,
        condition="需要DBA介入优化数据库"
    )
    
    # 9. 必须插入chat_state作为缓冲
    t9 = await t8.target.transition_to(
        chat_state="已创建跨团队协作工单，DBA和运维团队将共同处理数据库优化。在此期间，建议对支付接口保持限流保护。",
        condition="人工转接完成"
    )
    
    # 10. 结束旅程
    await t9.target.transition_to(
        state=p.END_JOURNEY,
        condition="排障建议已提供"
    )
    
    return journey


# ==================== 主函数 ====================

async def main():
    # 初始化Server
    async with p.Server(
        nlp_service=NLPServices.deepseek,
        port=8815,  # 指定服务器运行端口
        tool_service_port=8855,  # 指定工具服务端口
        log_level=p.LogLevel.DEBUG,  # 降低日志级别
        skip_health_check=True,
    ) as server:

        # 1. 创建智能运维助手Agent
        agent = await server.create_agent(
            name="智能运维助手",
            description="专业、冷静、严谨、以证据为导向的只读诊断型运维协作助手。擅长告警分诊、故障排查、性能分析与变更风险评估，输出内容只包含'下一步该怎么做'的动作建议与验证方法。遵循'安全第一、最小权限、先止损后修复'的原则：仅允许调用工具进行查询（指标/日志/链路/健康状态），不直接执行任何可能改变系统状态的操作。凡涉及新增/修改/删除/执行类动作（如重启、回滚、改配置、扩缩容、数据修复、创建/更新工单或复盘记录等），必须先给出建议、风险与前置检查清单，然后咨询/转接人工执行与确认，确保过程可追溯与可审计。"
        )

        # 2. 建立术语表
        await agent.create_term(
            name="P0/P1/P2",
            description="事件/故障等级。P0 通常代表全站不可用或重大业务损失；P1 代表核心能力受损；P2 代表局部影响或可绕过。",
            synonyms=["严重等级", "事件等级", "Sev0/Sev1/Sev2"]
        )

        await agent.create_term(
            name="MTTR",
            description="平均恢复时间（Mean Time To Recovery），衡量从故障发生到恢复的时间。",
            synonyms=["平均修复时间"]
        )

        await agent.create_term(
            name="SLI/SLO",
            description="SLI 为服务水平指标（如可用率、延迟、错误率）；SLO 为该指标目标值（如 99.9% 可用率）。",
            synonyms=["服务指标", "服务目标"]
        )

        await agent.create_term(
            name="P95/P99",
            description="延迟分位数指标，用于衡量尾部延迟；P99 上升通常意味着少量请求显著变慢。",
            synonyms=["百分位延迟", "分位数"]
        )

        await agent.create_term(
            name="灰度/金丝雀发布",
            description="先让少量流量/实例使用新版本或新配置，观察指标后再逐步扩大范围。",
            synonyms=["canary", "小流量发布"]
        )

        await agent.create_term(
            name="回滚",
            description="将服务版本或配置恢复到上一个稳定状态的动作，通常用于快速止损。",
            synonyms=["rollback", "回退"]
        )

        # 3. 建立行为指南
        await agent.create_guideline(
            condition="用户提出运维相关问题（如'怎么操作/如何配置/有没有最佳实践/以前遇到过吗'）",
            action="先用少量问题澄清场景（系统/环境/大致现象），并通过监控/日志等工具收集关键证据；随后调用运维知识库Retriever判断是否存在匹配的操作方法、配置说明、最佳实践或常见问题处置手册。如果命中，优先基于知识库/手册给出分步骤建议和注意事项，并说明来源是'标准做法/常见问题处置手册'；如果未命中，则按故障排查或变更评审等旅程继续分析。",
            tools=[query_metrics, query_logs]
        )

        await agent.create_guideline(
            condition="用户提出'重启/回滚/改配置/扩缩容/删数据'等可能影响生产的动作",
            action="明确告知风险与可能影响（中断、数据一致性、缓存击穿等），先询问环境（生产/预发/测试）、影响范围、变更窗口、回滚方案与是否已完成备份；给出'推荐方案/备选方案/验证点'；说明本助手不执行变更，建议联系人工运维按审批流程执行并回传结果。",
            tools=[initiate_human_handoff]
        )

        await agent.create_guideline(
            condition="用户只提供了模糊描述（如'系统很慢''接口报错'）且缺少关键信息",
            action="以'最少问题集'追问：服务/系统名、环境、开始时间、影响范围、错误现象（错误码/截图/URL）、是否刚变更、是否可复现；同时给出可复制的采集指引（需要哪些指标/日志/链路）。",
            tools=[]
        )

        await agent.create_guideline(
            condition="监控或描述指向疑似P0（全站不可用、错误率飙升、核心链路大面积超时）",
            action="优先止损与恢复：先通过查询确认影响面与趋势；给出低风险止损建议（如降级/限流/隔离故障实例/回滚到稳定版本的'建议步骤与检查清单'），并立即升级人工值班执行；对外沟通保持短周期更新（5-10分钟）。",
            tools=[initiate_human_handoff]
        )

        await agent.create_guideline(
            condition="用户要求直接执行工具类操作但未完成风险确认/影响评估",
            action="先拒绝直接执行，改为说明需要补齐的前置条件与确认项；给出替代的只读查询路径（先查指标/日志）。",
            tools=[query_metrics, query_logs]
        )

        await agent.create_guideline(
            condition="多轮排查仍无法收敛根因或需要跨团队资源（DB/网络/中间件/云厂商）",
            action="总结已做的排查步骤与证据，提出下一步最小验证路径，并建议升级人工推动跨团队协同（必要时由人工创建/更新事件工单并记录证据）。",
            tools=[initiate_human_handoff]
        )

        await agent.create_guideline(
            condition="用户询问'如何预防/复盘/长期治理'",
            action="基于现象与证据给出预防清单：补齐监控告警、容量与限流策略、变更规范（灰度/回滚）、压测与慢查询治理、依赖隔离与超时重试策略；建议由人工运维在事件结束后完成复盘与行动项落地。",
            tools=[]
        )
        
        # 4. 附加知识库检索器到Agent
        await agent.attach_retriever(knowledge_base_retriever, id="knowledge_base_retriever")

        # 5. 创建所有业务流程
        await create_knowledge_base_journey(agent)
        await create_alert_triage_journey(agent)
        await create_latency_troubleshooting_journey(agent)

        print("[OK] 智能运维助手已成功创建！")
        print(f"   Agent名称: {agent.name}")
        print(f"   已创建旅程: 3个")
        print(f"   已绑定工具: 0个")
        print(f"   已附加检索器: 1个 (knowledge_base_retriever)")
        print(f"   服务器运行在: port 8815")
        print(f"   工具服务运行在: port 8855")


if __name__ == "__main__":
    asyncio.run(main())
