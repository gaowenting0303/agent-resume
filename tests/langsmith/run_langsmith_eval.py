"""
自动化测试矩阵脚本 - 存放于 tests/langsmith/ 目录
"""
import os
import sys
from pathlib import Path

# ── 核心安全锁：动态将当前脚本的爷爷目录（即 agent_harness 根目录）加入系统路径 ──
# 这样无论你在哪个目录下敲命令，Python 都能死死定位到根目录
CURRENT_FILE = Path(__file__).resolve()
ROOT_DIR = CURRENT_FILE.parents[2]  # 从当前文件往上数3层，到达 agent_harness
sys.path.append(str(ROOT_DIR))

# 强制将工作目录切换回根目录，确保 server.py 内部的 BASE_DIR 定位准确
os.chdir(ROOT_DIR)

# ── 现在可以安全地从根目录导入你的服务端模块了 ──
from server import call_tool, JD_PATH, RESUME_PATH

async def run_test():
    print(f"🚀 正在检查基础素材（当前根目录: {ROOT_DIR}）...")
    if not RESUME_PATH.exists() or not JD_PATH.exists():
        print(f"❌ 错误：请检查 {RESUME_PATH} 和 {JD_PATH} 是否存在！")
        return

    print("🤖 正在绕过前端，从 tests 子目录安全呼叫后端工具并连接 DeepSeek...")
    
    # 模拟客户端调用系统的核心改写功能
    result = await call_tool(
        name="rewrite_section",
        arguments={
            "section_name": "深度学习科研项目",  # 填你 resume.md 里包含的一个真实经历名字
            "match_type": "核心匹配"
        }
    )
    
    print("\n🎉 【DeepSeek 返回的优化简历结果如下】:")
    print(result[0].text)
    print("\n✨ 提示：全链路追踪已同步发送至 LangSmith！")

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_test())