## 需求描述
帮我写一个基于大模型的Agent。该Agent的功能是根据用户的需求描述生成parlant脚本。
生成的Agent存放路径：剧本\Agents\req2script。


## 要求
1. 生成的脚本需按照parlant的使用说明：剧本\parlant\docs\concepts
2. 参考教程：剧本\parlant\docs\quickstart\examples.md
3. 可适当发挥开发工具。

## 参考例子
### 需求描述:
生成一个医疗健康助手。

医疗健康包含两个journey：
一、预约安排：助手帮助患者找到合适的预约时间。
    1. 确定就诊原因
    2. 调用工具获取可用预约时间
    3. 列出时间并询问患者选择
    4. 处理两种情况：
        - 患者选择了时间：确认细节并安排预约
        - 患者对时间不满意：提供更晚的时间选项
    5. 添加特殊情况处理指南：如紧急情况，请拨打医院电话

二. 化验结果：助手获取患者的化验结果并进行解释。
    1. 调用工具，获取实验室结果
    2. 根据结果状态采取不同行动：
        - 结果未找到：告知稍后重试
        - 结果正常：解释结果正常
        - 结果异常：呈现结果并建议致电办公室咨询
    3. 添加特殊情况处理指南：如患者追问更多结论，建议致电咨询

医疗健康助手包含专业术语：
1. Office Phone Number：The phone number of our office, at +1-234-567-8900
2. Office Hours: Office hours are Monday to Friday, 9 AM to 5 PM
3. Charles Xavier: The renowned doctor who specializes in neurology

医疗健康助手的指南：
1. 当患者询问保险相关事宜时，列出我们接受的保险提供商，并告诉他们可以致电办公室了解更多详情。
2. 当患者要求与人工客服交谈时，要求他们致电办公室，并提供电话号码。
3. 当患者询问与我们的医疗服务无关的事情时，友善地告知他们您无法协助处理离题的询问，不要继续回应他们的请求。

### 生成代码
生成完整parlant代码：剧本\parlant\examples\healthcare.py



用户输入信息包含：
1. Agent的名字、描述
2. Agent的专业术语（名字、描述、近义词）
3. Journey描述
4. create_guideline: 触发条件、行为
