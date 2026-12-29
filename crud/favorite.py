from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News


async def is_favorite(db: AsyncSession, user_id: int, news_id: int) -> bool:
    result = await db.execute(
        select(Favorite.id).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    )
    return result.scalar_one_or_none() is not None


async def add_favorite(db: AsyncSession, user_id: int, news_id: int):
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    )
    favorite = result.scalar_one_or_none()
    if favorite:
        return favorite
    favorite = Favorite(user_id=user_id, news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite


async def remove_favorite(db: AsyncSession, user_id: int, news_id: int) -> int:
    result = await db.execute(
        delete(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    )
    await db.commit()
    return result.rowcount


async def clear_favorites(db: AsyncSession, user_id: int) -> int:
    result = await db.execute(delete(Favorite).where(Favorite.user_id == user_id))
    await db.commit()
    return result.rowcount


async def get_favorite_list(db: AsyncSession, user_id: int, offset: int = 0, limit: int = 10):
    total = (await db.execute(
        select(func.count(Favorite.id)).where(Favorite.user_id == user_id)
    )).scalar_one()

    stmt = (
        select(Favorite, News)
        .join(News, Favorite.news_id == News.id)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc(), Favorite.id.desc())
        .offset(offset)
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    items = [
        {
            "id": news.id,
            "title": news.title,
            "description": news.description,
            "image": news.image,
            "author": news.author,
            "views": news.views,
            "categoryId": news.category_id,
            "publishTime": news.publish_time.strftime("%Y-%m-%d %H:%M"),
            "favoriteTime": favorite.created_at.strftime("%Y-%m-%d %H:%M"),
        }
        for favorite, news in rows
    ]
    return items, total
