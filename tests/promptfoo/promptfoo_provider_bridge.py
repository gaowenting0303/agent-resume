import sys
import json
import asyncio
from pathlib import Path

# ================= 开源自适应动态寻路 =================
CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent.parent

# 将动态算出的根目录加入系统路径，确保导入server.py
sys.path.append(str(ROOT_DIR))
import server  # 导入MCP Server
# ====================================================

from openai import AsyncOpenAI

async def run_test(resume_file, jd_file, match_type, section_name):
    """核心业务流水线"""
    resume_content = Path(resume_file).read_text(encoding="utf-8")
    jd_content = Path(jd_file).read_text(encoding="utf-8")
    
    # 模拟加载到系统的临时/全局路径
    server.RESUME_PATH.write_text(resume_content, encoding="utf-8")
    server.JD_PATH.write_text(jd_content, encoding="utf-8")
    
    # 触发 server.py 里的工具
    res = await server.call_tool("rewrite_section", {
        "section_name": section_name,
        "match_type": match_type,
        "angle": "自动"
    })
    
    mcp_prompt_to_llm = res[0].text
    
    client = AsyncOpenAI(
        api_key="Your_DeepSeek_API_Key",  # 替换为你的 DeepSeek API Key
        base_url="https://api.deepseek.com"  
    )
    
    safe_prompt = mcp_prompt_to_llm.encode('utf-8', errors='ignore').decode('utf-8')
    
    response = await client.chat.completions.create(
        model="deepseek-v4-pro",  
        messages=[{"role": "user", "content": safe_prompt}],
        temperature=0.2, 
    )
    return response.choices[0].message.content


def call_api(prompt, options, context):
    """
    Promptfoo 官方标准的 Python Provider 核心入口函数
    Promptfoo 会自动并发调用这个函数，并将 yaml 里的变量通过 context 字典直接传进来
    """
    # 1. 从上下文中直接安全抓取变量对象，不再需要 argparse 解析命令行了
    vars_dict = context.get('vars', {})
    resume_path = vars_dict.get('resume_path')
    jd_path = vars_dict.get('jd_path')
    match_type = vars_dict.get('match_type')
    section_name = vars_dict.get('section_name')
    
    if not all([resume_path, jd_path, match_type, section_name]):
        return {"error": "测试配置错误：yaml的vars中缺少必要的简历或JD路径参数"}
        
    try:
        # 2. 驱动异步的简历改写流水线
        result_text = asyncio.run(run_test(
            resume_file=resume_path,
            jd_file=jd_path,
            match_type=match_type,
            section_name=section_name
        ))
        # 3. 将改写结果返回给 Promptfoo 进行断言
        return {"output": result_text}
    except Exception as e:
        return {"error": f"测试桥接器内部发生崩溃: {str(e)}"}