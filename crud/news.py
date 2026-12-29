from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from models.news import Category, News


async def get_catagories(db:AsyncSession,skip:int=0,limit:int=100):
    result=await db.execute(select(Category).order_by(Category.sort_order.asc(),Category.id.asc()).offset(skip).limit(limit))
    return result.scalars().all()


async def get_news_list(db:AsyncSession,category_id:int,skip:int=0,limit:int=10):
    #查询指定分类下的所有新闻：必须排序，否则分页顺序不稳定（翻页会重复/漏数据）
    #先按发布时间倒序，时间相同的再用 id 倒序兜底，保证顺序唯一
    result=await db.execute(select(News).where(News.category_id==category_id).order_by(News.publish_time.desc(),News.id.desc()).offset(skip).limit(limit))
    return result.scalars().all()

async def get_news_count(db:AsyncSession,category_id:int):
    result=await db.execute(select(func.count(News.id)).where(News.category_id==category_id))
    return result.scalar_one()#只能有一个结果

async def get_news_detail(db:AsyncSession,news_id:int):
    result=await db.execute(select(News).where(News.id==news_id))
    return result.scalar_one_or_none()#查不到返回 None

async def increase_news_views(db:AsyncSession,news_id:int):
    stmt=update(News).where(News.id==news_id).values(views=News.views+1)
    result=await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0

async def get_related_news(db:AsyncSession,news_id:int,category_id:int,limit:int=8):
    stmt=select(News).where(
        News.id!=news_id,
        News.category_id==category_id
    ).order_by(
        News.views.desc(),#默认升序  desc默认降序
        News.publish_time.desc()
    ).limit(limit)
    result=await db.execute(stmt)
    related_news=result.scalars().all()
    return [
        {
            "id": news_detail.id,
            "title": news_detail.title,
            "content": news_detail.content,
            "image": news_detail.image,
            "author": news_detail.author,
            "publishTime": news_detail.publish_time.strftime("%Y-%m-%d %H:%M"),
            "categoryId": news_detail.category_id,
            "views": news_detail.views,
        }
    for news_detail in related_news]

