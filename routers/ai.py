import httpx
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from config.ai_conf import AI_CONFIG
from config.db_conf import get_db
from crud import ai_chat as ai_chat_crud
from models.users import User
from schemas.ai import AiChatRequest
from utils.auth import get_optional_user
from utils.response import success_response, error_response

router = APIRouter(prefix="/api/ai", tags=["ai"])

SYSTEM_PROMPT = "你是头条新闻App的AI助手，回答简洁、友好，使用中文。"


@router.post("/chat")
async def chat(
        payload: AiChatRequest,
        current_user: User | None = Depends(get_optional_user),
        db: AsyncSession = Depends(get_db),
):
    if not AI_CONFIG["api_key"]:
        return error_response("AI服务未配置，请设置 DASHSCOPE_API_KEY 或 AI_API_KEY 环境变量", 503)

    # 组装上下文：系统提示 + 最近 10 条历史对话 + 本次提问
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in payload.history[-10:]:
        if item.role in ("user", "assistant") and item.content:
            messages.append({"role": item.role, "content": item.content})
    messages.append({"role": "user", "content": payload.message})

    url = f"{AI_CONFIG['base_url'].rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {AI_CONFIG['api_key']}",
        "Content-Type": "application/json",
    }
    body = {
        "model": AI_CONFIG["model"],
        "messages": messages,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=body, headers=headers)
    except httpx.HTTPError:
        return error_response("AI服务连接失败，请稍后重试", 503)

    if resp.status_code != 200:
        return error_response("AI服务调用失败，请检查模型配置或API Key", 502)

    data = resp.json()
    try:
        reply = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return error_response("AI返回内容解析失败", 502)

    # 登录用户自动保存聊天记录到 ai_chat 表
    saved = False
    if current_user is not None:
        await ai_chat_crud.save_ai_chat(db, current_user.id, payload.message, reply)
        saved = True

    return success_response("AI回复成功", {"reply": reply, "saved": saved})
