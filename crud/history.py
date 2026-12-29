from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


async def add_history(db: AsyncSession, user_id: int, news_id: int):
    result = await db.execute(
        select(History)
        .where(History.user_id == user_id, History.news_id == news_id)
        .order_by(History.id.desc())
    )
    history = result.scalars().first()
    if history:
        # 同一用户重复浏览同一篇新闻：不新增记录，只刷新浏览时间
        history.view_time = datetime.now()
    else:
        history = History(user_id=user_id, news_id=news_id, view_time=datetime.now())
        db.add(history)
    await db.commit()
    await db.refresh(history)
    return history


async def delete_history(db: AsyncSession, user_id: int, news_id: int) -> int:
    result = await db.execute(
        delete(History).where(History.user_id == user_id, History.news_id == news_id)
    )
    await db.commit()
    return result.rowcount


async def clear_history(db: AsyncSession, user_id: int) -> int:
    result = await db.execute(delete(History).where(History.user_id == user_id))
    await db.commit()
    return result.rowcount


async def get_history_list(db: AsyncSession, user_id: int, limit: int = 50):
    stmt = (
        select(History, News)
        .join(News, History.news_id == News.id)
        .where(History.user_id == user_id)
        .order_by(History.view_time.desc(), History.id.desc())
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return [
        {
            "id": news.id,
            "title": news.title,
            "description": news.description,
            "image": news.image,
            "author": news.author,
            "views": news.views,
            "categoryId": news.category_id,
            "publishTime": news.publish_time.strftime("%Y-%m-%d %H:%M"),
            "viewTime": history.view_time.strftime("%Y-%m-%d %H:%M"),
        }
        for history, news in rows
    ]
