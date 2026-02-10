from flask import Flask, render_template, request, jsonify
import os
import sys
import traceback
from pathlib import Path

print("启动应用...", file=sys.stderr)

from dotenv import load_dotenv
load_dotenv()

# 获取当前脚本所在的目录
current_dir = Path(__file__).parent
template_dir = current_dir / "templates"

print(f"当前目录: {current_dir}", file=sys.stderr)
print(f"模板目录: {template_dir}", file=sys.stderr)
print(f"模板目录是否存在: {template_dir.exists()}", file=sys.stderr)

# 显式指定模板目录
app = Flask(__name__, template_folder=str(template_dir))

# 支持的模型映射
MODEL_MAPPING = {
    "qwen3-max": "qwen-max",
    "qwen3-coder-plus": "qwen-coder-plus",
    "deepseek-v3.2": "deepseek-chat",
    "deepseek-chat": "deepseek-chat",
    "deepseek-coder": "deepseek-coder"
}


def create_openai_client(api_key, base_url):
    """创建OpenAI客户端，完全避免代理相关问题"""
    import openai
    from openai import OpenAI
    import httpx
    
    # 保存当前的环境变量
    original_environ = {}
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']
    
    for var in proxy_vars:
        if var in os.environ:
            original_environ[var] = os.environ[var]
            del os.environ[var]
    
    try:
        # 创建没有代理的httpx客户端
        http_client = httpx.Client(
            limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
            timeout=120.0
        )
        
        # 创建OpenAI客户端
        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            http_client=http_client
        )
        return client
    finally:
        # 恢复原始环境变量
        for var in proxy_vars:
            if var in original_environ:
                os.environ[var] = original_environ[var]
            elif var in os.environ:
                del os.environ[var]


def generate_parlant_script_with_llm(requirement: str, model: str = "qwen3") -> str:
    """
    Use specified model to generate a parlant script from user requirement
    """
    # Map model name to actual model identifier
    actual_model = MODEL_MAPPING.get(model, model)
    
    # 根据实际模型名称判断使用哪个API服务
    if "deepseek" in actual_model.lower():
        # 使用DeepSeek API密钥
        api_key = os.environ.get("DEEPSEEK_API_KEY")
        if not api_key:
            api_key = os.environ.get("DASHSCOPE_API_KEY")  # 作为备用
        base_url = "https://api.deepseek.com/v1"
    else:
        # 使用阿里云DashScope API密钥
        api_key = os.environ.get("DASHSCOPE_API_KEY")
        if not api_key:
            api_key = os.environ.get("DEEPSEEK_API_KEY")  # 作为备用
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY or DASHSCOPE_API_KEY environment variable not set")
    
    try:
        from openai import OpenAI
    except ImportError as e:
        raise ImportError("openai package not installed. Please install it with: pip install openai")
    
    # Initialize OpenAI client
    client = create_openai_client(api_key, base_url)
    
    # Create prompt for the model
    # Read prompt from file
    prompt_file_path = current_dir / "prompt/requirement_to_parlant_script_prompt.md"
    try:
        with open(prompt_file_path, 'r', encoding='utf-8') as f:
            prompt_template = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Prompt file not found: {prompt_file_path}")
    except Exception as e:
        raise Exception(f"Error reading prompt file: {str(e)}")

    # Append user's conversation to theconversation prompt
    prompt = f"{prompt_template}\n{requirement}"
    
    try:
        # Call specified model
        completion = client.chat.completions.create(
            model=actual_model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that generates Parlant agent scripts."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=8000
        )
        
        # Extract generated code
        generated_script = completion.choices[0].message.content
        
        # Clean up the response if needed
        # Remove markdown code block markers if present
        if generated_script.startswith("``python"):
            generated_script = generated_script[10:]
        if generated_script.startswith("```"):
            generated_script = generated_script[3:]
        if generated_script.endswith("```"):
            generated_script = generated_script[:-3]
            
        return generated_script.strip()
        
    except Exception as e:
        raise Exception(f"Error calling {actual_model} model: {str(e)}")

def generate_requirement_description_with_llm(conversation: str, model: str = "qwen3") -> str:
    """
    Use specified model to generate requirement description from conversation history or script
    """
    # Map model name to actual model identifier
    actual_model = MODEL_MAPPING.get(model, model)

    # 根据实际模型名称判断使用哪个API服务
    if "deepseek" in actual_model.lower():
        # 使用DeepSeek API密钥
        api_key = os.environ.get("DEEPSEEK_API_KEY")
        if not api_key:
            api_key = os.environ.get("DASHSCOPE_API_KEY")  # 作为备用
        base_url = "https://api.deepseek.com/v1"
    else:
        # 使用阿里云DashScope API密钥
        api_key = os.environ.get("DASHSCOPE_API_KEY")
        if not api_key:
            api_key = os.environ.get("DEEPSEEK_API_KEY")  # 作为备用
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY or DASHSCOPE_API_KEY environment variable not set")

    try:
        from openai import OpenAI
    except ImportError as e:
        raise ImportError("openai package not installed. Please install it with: pip install openai")

    # Initialize OpenAI client
    client = create_openai_client(api_key, base_url)

    # Read prompt from file
    # "conversation_to_parlant_requirement_prompt.md"
    #  "prompt/generate_parlant_requirement_prompt.md"
    prompt_file_path = current_dir / "prompt/new_conversation_to_parlant_requirement_prompt.md"
    try:
        with open(prompt_file_path, 'r', encoding='utf-8') as f:
            prompt_template = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Prompt file not found: {prompt_file_path}")
    except Exception as e:
        raise Exception(f"Error reading prompt file: {str(e)}")

    # Append user's conversation to the prompt
    prompt = f"{prompt_template}\n{conversation}"
    
    try:
        # Call specified model
        completion = client.chat.completions.create(
            model=actual_model,
            messages=[
                {"role": "system", "content": "You are a professional requirements analyst that generates clear requirement descriptions from conversation history or scripts."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        
        # Extract generated description
        generated_description = completion.choices[0].message.content
        
        # Clean up the response if needed
        # Remove markdown code block markers if present
        if generated_description.startswith("```"):
            generated_description = generated_description[3:]
        if generated_description.endswith("```"):
            generated_description = generated_description[:-3]
            
        return generated_description.strip()
        
    except Exception as e:
        raise Exception(f"Error calling {actual_model} model: {str(e)}")

@app.route('/')
def index():
    print("访问主页", file=sys.stderr)
    return render_template('index.html')

@app.route('/requirement')
def requirement():
    print("访问需求描述页面", file=sys.stderr)
    return render_template('req_description.html')

@app.route('/generate', methods=['POST'])
def generate():
    try:
        print("生成脚本请求", file=sys.stderr)
        data = request.get_json()
        requirements = data.get('requirements', '')
        model = data.get('model', 'qwen3')
        
        if not requirements:
            return jsonify({'error': 'Requirements are required'}), 400
        
        # Generate the script
        script = generate_parlant_script_with_llm(requirements, model)
        
        return jsonify({'script': script})
        
    except Exception as e:
        print(f"生成脚本错误: {str(e)}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return jsonify({'error': str(e)}), 500

@app.route('/generate-description', methods=['POST'])
def generate_description():
    try:
        print("生成需求描述请求", file=sys.stderr)
        data = request.get_json()
        conversation = data.get('conversation', '')
        model = data.get('model', 'qwen3')
        
        if not conversation:
            return jsonify({'error': 'Conversation content is required'}), 400
        
        # Generate the requirement description
        description = generate_requirement_description_with_llm(conversation, model)
        
        return jsonify({'description': description})
        
    except Exception as e:
        print(f"生成需求描述错误: {str(e)}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("准备启动Flask应用...", file=sys.stderr)
    try:
        # 检查模板目录
        if not template_dir.exists():
            print(f"错误: 找不到模板目录 {template_dir}", file=sys.stderr)
            sys.exit(1)
            
        index_html = template_dir / "index.html"
        req_description_html = template_dir / "req_description.html"
            
        if not index_html.exists():
            print(f"错误: 找不到模板文件 {index_html}", file=sys.stderr)
            sys.exit(1)
            
        if not req_description_html.exists():
            print(f"错误: 找不到模板文件 {req_description_html}", file=sys.stderr)
            sys.exit(1)
            
        print("模板文件检查通过", file=sys.stderr)
        print("启动Flask服务器: http://127.0.0.1:5000", file=sys.stderr)
        app.run(debug=True, host='127.0.0.1', port=5000)
    except Exception as e:
        print(f"启动失败: {str(e)}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)
