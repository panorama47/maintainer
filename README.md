# Parlant Script Generator Web App

这是一个基于网页的Parlant脚本生成工具，用户可以通过网页界面输入需求描述，系统将调用大模型生成相应的Parlant脚本。

## 功能特点

1. 网页界面输入需求描述
2. 支持多种大模型选择：
   - qwen3-max
   - qwen3-coder-plus
   - deepseek-v3.2
3. 调用选定的大模型生成Parlant脚本
4. 实时展示生成的代码
5. 左右布局界面，便于同时查看需求和生成结果
6. 支持保存生成的脚本到指定目录
7. 支持下载生成的脚本文件

## 安装依赖

```bash
pip install -r requirements.txt
```

## 环境变量设置

需要设置DashScope API密钥：

```bash
export DASHSCOPE_API_KEY=your_api_key_here
```

## 运行应用

```bash
python web_app.py
```

然后在浏览器中打开 `http://localhost:5000` 访问应用。

## 使用方法

1. 在左侧文本框中输入您的需求描述
2. 从下拉菜单中选择希望使用的大模型：
   - Qwen3-Max: 功能强大的通用模型
   - Qwen3-Coder-Plus: 专为代码生成优化的模型
   - DeepSeek-V3.2: DeepSeek系列的高性能模型
3. 点击"生成 Parland 脚本"按钮
4. 在右侧查看生成的代码
5. 在文件名输入框中输入想要的文件名
6. （可选）在保存路径输入框中输入自定义保存路径，留空则使用默认路径
7. 点击"保存脚本"按钮将代码保存到指定目录
8. 点击"下载脚本"按钮将代码文件下载到本地

## 技术实现

- 后端：Flask框架
- 前端：原生HTML/CSS/JavaScript
- AI模型：通过DashScope API调用多种大模型
- 默认保存目录：generated_scripts（相对于应用运行目录）