import os


def _resolve_ai_config() -> dict:
    """按优先级读取大模型配置，兼容任意 OpenAI 协议的服务（DeepSeek / DashScope 等）"""
    if os.getenv("AI_API_KEY"):
        return {
            "api_key": os.getenv("AI_API_KEY", ""),
            "base_url": os.getenv("AI_BASE_URL", "https://api.deepseek.com/v1"),
            "model": os.getenv("AI_MODEL", "deepseek-chat"),
        }
    if os.getenv("DEEPSEEK_API_KEY"):
        return {
            "api_key": os.getenv("DEEPSEEK_API_KEY", ""),
            "base_url": "https://api.deepseek.com/v1",
            "model": os.getenv("AI_MODEL", "deepseek-chat"),
        }
    # 阿里云百炼 DashScope 兼容 OpenAI 模式
    return {
        "api_key": os.getenv("DASHSCOPE_API_KEY", ""),
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": os.getenv("AI_MODEL", "qwen3-max-preview"),
    }


AI_CONFIG = _resolve_ai_config()
