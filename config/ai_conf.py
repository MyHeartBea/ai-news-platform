import os


def _resolve_ai_config() -> dict:
    """按优先级读取大模型配置，兼容任意 OpenAI 协议的服务（硅基流动 / DeepSeek / DashScope 等）。

    注意：os.getenv 的默认值只在变量不存在时生效，容器编排里如果把变量注入成空字符串，
    必须用 `or` 兜底，否则 base_url 会变成空串导致请求地址错误。
    """
    if os.getenv("AI_API_KEY"):
        return {
            "api_key": os.getenv("AI_API_KEY"),
            "base_url": os.getenv("AI_BASE_URL") or "https://api.siliconflow.cn/v1",
            "model": os.getenv("AI_MODEL") or "Qwen/Qwen2.5-7B-Instruct",
        }
    if os.getenv("DEEPSEEK_API_KEY"):
        return {
            "api_key": os.getenv("DEEPSEEK_API_KEY"),
            "base_url": os.getenv("AI_BASE_URL") or "https://api.deepseek.com/v1",
            "model": os.getenv("AI_MODEL") or "deepseek-chat",
        }
    # 阿里云百炼 DashScope 兼容 OpenAI 模式
    return {
        "api_key": os.getenv("DASHSCOPE_API_KEY", ""),
        "base_url": os.getenv("AI_BASE_URL") or "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": os.getenv("AI_MODEL") or "qwen3-max-preview",
    }


def _resolve_embedding_config() -> dict:
    """向量模型配置：默认走硅基流动 bge-m3（1024 维，中英文通用）"""
    api_key = (
        os.getenv("EMBEDDING_API_KEY")
        or os.getenv("AI_API_KEY")
        or os.getenv("DASHSCOPE_API_KEY", "")
    )
    base_url = (
        os.getenv("EMBEDDING_BASE_URL")
        or os.getenv("AI_BASE_URL")
        or "https://api.siliconflow.cn/v1"
    )
    return {
        "api_key": api_key,
        "base_url": base_url,
        "model": os.getenv("EMBEDDING_MODEL") or "BAAI/bge-m3",
        "dim": int(os.getenv("EMBEDDING_DIM") or "1024"),
    }


AI_CONFIG = _resolve_ai_config()
EMBEDDING_CONFIG = _resolve_embedding_config()
