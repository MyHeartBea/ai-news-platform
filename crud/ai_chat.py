from sqlalchemy.ext.asyncio import AsyncSession

from models.ai_chat import AiChat


async def save_ai_chat(db: AsyncSession, user_id: int, message: str, response: str):
    chat = AiChat(user_id=user_id, message=message, response=response)
    db.add(chat)
    await db.commit()
    await db.refresh(chat)
    return chat
