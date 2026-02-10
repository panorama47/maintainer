import sys
import os
import asyncio
import json

# 设置路径 - 假设 parlant 已通过 Poetry 安装
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# 直接从已安装的包导入 parlant
import parlant.sdk as p
from parlant.sdk import NLPServices

from dotenv import load_dotenv
import os

# 确保加载环境变量
load_dotenv()
print(f"DEEPSEEK_API_KEY loaded: {'Yes' if os.getenv('DEEPSEEK_API_KEY') else 'No'}")
if not os.getenv('DEEPSEEK_API_KEY'):
    print("警告: DEEPSEEK_API_KEY 未设置，请检查 .env 文件")

# 定义工具
@p.tool
async def query_structured_deposit(context: p.ToolContext, product_name: str) -> p.ToolResult:
    # 模拟查询结构性存款产品信息
    return p.ToolResult(data={
        "name": product_name,
        "duration": "1年",
        "expected_yield": "3.5%",
        "link": f"https://example.com/{product_name}"
    })

@p.tool
async def guide_purchase(context: p.ToolContext, product_name: str) -> p.ToolResult:
    # 模拟提供购买指导
    return p.ToolResult(data={
        "steps": [
            "访问手机银行APP",
            "搜索产品名称",
            "点击购买"
        ],
        "link": f"https://example.com/purchase/{product_name}"
    })

@p.tool
async def register_discount(context: p.ToolContext, customer_id: str) -> p.ToolResult:
    # 模拟登记客户信息以获取优惠
    return p.ToolResult(data="登记成功，您将收到优惠通知")

@p.tool
async def query_high_yield_products(context: p.ToolContext, risk_level: str) -> p.ToolResult:
    # 模拟查询高收益但风险较高的产品
    return p.ToolResult(data=[
        {"name": "高收益产品A", "expected_yield": "5%", "risk_level": "高", "link": "https://example.com/high-yield-A"},
        {"name": "高收益产品B", "expected_yield": "4.5%", "risk_level": "中", "link": "https://example.com/high-yield-B"}
    ])

@p.tool
async def query_redemption_rules(context: p.ToolContext, product_name: str) -> p.ToolResult:
    # 模拟查询产品的赎回规则
    return p.ToolResult(data={
        "holding_period": "1年",
        "redemption_time": "T+1到账",
        "arrival_time": "下一个工作日"
    })

@p.tool
async def query_holdings(context: p.ToolContext, customer_id: str) -> p.ToolResult:
    # 模拟查询客户的持仓情况
    return p.ToolResult(data=[
        {"name": "产品A", "amount": "10000元", "yield": "3%", "status": "持有中"},
        {"name": "产品B", "amount": "20000元", "yield": "2.5%", "status": "持有中"}
    ])

async def create_glossary(agent):
    await agent.create_term(name="结构性存款", description="一种保本且保证最低收益的理财产品", synonyms=["保底理财"])
    await agent.create_term(name="年化收益率", description="预期或实际的年化投资回报率", synonyms=["收益率", "年利率"])
    await agent.create_term(name="T+1到账", description="赎回资金在下一个工作日到账", synonyms=["次日到账"])
    await agent.create_term(name="定投", description="定期定额投资,通常用于基金等金融产品", synonyms=["定期投资", "定额投资"])

async def create_guidelines(agent):
    await agent.create_guideline(condition="客户询问保底理财产品", action="推荐结构性存款,并提供具体的产品链接和预期收益率", tools=[query_structured_deposit])
    await agent.create_guideline(condition="客户询问购买流程", action="提供详细的购买步骤,包括通过链接跳转至手机银行APP或直接搜索产品名称", tools=[guide_purchase])
    await agent.create_guideline(condition="客户询问是否有礼物或优惠", action="告知当前有无优惠活动,如微信立减金,并登记客户信息以便后续通知", tools=[register_discount])
    await agent.create_guideline(condition="客户询问其他高收益产品", action="解释高收益产品通常伴随较高风险,并推荐适合客户风险偏好的产品", tools=[query_high_yield_products])
    await agent.create_guideline(condition="客户询问产品赎回规则", action="解释产品的持有期限和赎回规则,例如T+1到账", tools=[query_redemption_rules])
    await agent.create_guideline(condition="客户询问持仓产品的变动", action="提醒客户可以随时查看持仓情况,并承诺在产品表现不佳时及时提醒更换", tools=[query_holdings])

async def create_journey_recommend_product(agent):
    journey = await agent.create_journey(title="理财产品推荐", conditions=["客户询问理财产品", "客户要求推荐短期理财产品", "客户询问特定类型的产品(如保底理财)"], description="根据客户需求推荐合适的理财产品,提供详细的产品信息和购买指导")

    # 询问客户需求
    t1 = await journey.initial_state.transition_to(tool_state=query_structured_deposit, condition="获取需求")
    t2 = await t1.target.transition_to(chat_state="我们为您推荐以下结构性存款产品：{{data['name']}}，期限为{{data['duration']}}, 预期年化收益率为{{data['expected_yield']}}。您可以通过这个链接了解更多详情：{{data['link']}}", condition="产品匹配")

    # 提供产品详情
    t3 = await t2.target.transition_to(tool_state=guide_purchase, condition="客户感兴趣")
    t4 = await t3.target.transition_to(chat_state="您可以按照以下步骤购买该产品：\n1. {{data['steps'][0]}}\n2. {{data['steps'][1]}}\n3. {{data['steps'][2]}}\n您也可以直接点击这个链接进行购买：{{data['link']}}", condition="客户理解")

    # 确认购买意向
    t5 = await t4.target.transition_to(chat_state="您是否决定购买该产品？", condition="确认购买意向")
    t6 = await t5.target.transition_to(state=p.END_JOURNEY, condition="客户决定购买")
    t7 = await t5.target.transition_to(state=p.END_JOURNEY, condition="客户放弃")

async def create_journey_product_consultation(agent):
    journey = await agent.create_journey(title="理财产品咨询", conditions=["客户询问理财产品细节", "客户询问产品风险", "客户询问产品赎回规则"], description="回答客户关于理财产品的详细问题,确保客户充分了解产品特性")

    # 询问产品细节
    t1 = await journey.initial_state.transition_to(tool_state=query_structured_deposit, condition="获取问题")
    t2 = await t1.target.transition_to(chat_state="您询问的产品是{{data['name']}}，期限为{{data['duration']}}, 预期年化收益率为{{data['expected_yield']}}。您可以通过这个链接了解更多详情：{{data['link']}}", condition="产品匹配")

    # 解释产品特性
    t3 = await t2.target.transition_to(tool_state=query_redemption_rules, condition="客户关心赎回")
    t4 = await t3.target.transition_to(chat_state="该产品的赎回规则如下：\n- 持有期：{{data['holding_period']}}\n- 赎回时间：{{data['redemption_time']}}\n- 到账时间：{{data['arrival_time']}}", condition="客户关心赎回")

    # 提供替代方案
    t5 = await t4.target.transition_to(tool_state=query_high_yield_products, condition="客户不满意")
    t6 = await t5.target.transition_to(chat_state="我们还为您提供了一些高收益但风险较高的产品：\n- 产品A: 预期年化收益率为{{data[0]['expected_yield']}}, 风险等级为{{data[0]['risk_level']}}，链接：{{data[0]['link']}}\n- 产品B: 预期年化收益率为{{data[1]['expected_yield']}}, 风险等级为{{data[1]['risk_level']}}，链接：{{data[1]['link']}}", condition="提供替代方案")

    # 确认客户  满意
    t7 = await t6.target.transition_to(chat_state="您是否满意这些替代方案？", condition="确认客户满意")
    t8 = await t7.target.transition_to(state=p.END_JOURNEY, condition="客户满意")
    t9 = await t7.target.transition_to(chat_state="请告诉我您的具体需求，我们将为您提供更合适的产品建议。", condition="客户不接受")

async def main():
    async with p.Server(
        port=8818,  # 指定服务器运行端口
        tool_service_port=8838,  # 指定工具服务端口
        nlp_service=NLPServices.deepseek,
        log_level=p.LogLevel.TRACE,
        skip_health_check=True,  # 跳过健康检查
    ) as server:
        agent = await server.create_agent(name="理财顾问", description="专业、友好的理财助手,帮助客户了解和选择合适的理财产品,提供最新的产品信息和市场动态。")
        
        await agent.create_guideline(condition="给用户推荐理财产品", action="只能推荐清单内的产品，禁止编造。清单如果没符合用户需求的产品，告知用户没有。", tools=[query_structured_deposit])
        await create_glossary(agent)
        await create_guidelines(agent)
        await create_journey_recommend_product(agent)
        await create_journey_product_consultation(agent)

if __name__ == "__main__":
    asyncio.run(main())
