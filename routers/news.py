from fastapi import APIRouter,Depends,Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession

from crud import news
from config.db_conf import get_db
from utils.cache import get_cache, set_cache, cache_key
from utils.response import success_response, error_response
#创建API实例
#prefix 路由前缀 (API 接口文档)
#tags 分组 标签

router = APIRouter(prefix="/api/news",tags=["news"])

#接口实现流程
#1模块化路由 API->接口文档
#2定义模型类(根据数据库表设计文档设计)
#3在crud文件夹里创建文件，封装操作数据库方法
#4在路由处理函数里面调用crud封装好的方法
@router.get("/categories")
async def get_categories(skip:int=0,limit:int=100,db:AsyncSession=Depends(get_db)):
    #缓存策略：先查 Redis，命中直接返回；未命中查数据库后写回缓存（5 分钟过期）
    key = cache_key("news:categories", skip, limit)
    cached = await get_cache(key)
    if cached is not None:
        return success_response("获取新闻分类成功", cached)

    #先获取数据库里面的新闻分类数据->先定义模型类->封装查询方法后调用
    catagories=await news.get_catagories(db,skip,limit)
    data = jsonable_encoder(catagories)
    await set_cache(key, data)
    return success_response("获取新闻分类成功",data)

@router.get("/list")
async def get_news(
        category_id:int=Query(...,alias="categoryId"),
        page:int=Query(1,ge=1),#page 必须>=1，否则 offset 为负数 MySQL 直接报 500
        page_size:int=Query(10,alias="pageSize",ge=1,le=100),
        db:AsyncSession=Depends(get_db)
):
    #缓存策略：按「分类+页码+每页条数」缓存列表结果，命中直接返回
    key = cache_key("news:list", category_id, page, page_size)
    cached = await get_cache(key)
    if cached is not None:
        return success_response("获取新闻列表成功", cached)

    offset=(page-1)*page_size
    news_list=await news.get_news_list(db,category_id,offset,page_size)
    total=await news.get_news_count(db,category_id)
    has_more=(offset +len(news_list)) < total
    #ORM 对象的字段名是数据库列名(publish_time/category_id)，前端要的是 publishTime/categoryId，
    #所以在这里转成 dict 输出，顺便只输出列表需要的字段(不返回 content)
    data=[
        {
            "id":n.id,
            "title":n.title,
            "description":n.description,
            "image":n.image,
            "author":n.author,
            "views":n.views,
            "categoryId":n.category_id,
            "publishTime":n.publish_time.strftime("%Y-%m-%d %H:%M"),
        }
        for n in news_list
    ]
    payload = {
        "list":data,
        "total":total,
        "hasMore":has_more
    }
    await set_cache(key, payload)
    return success_response("获取新闻列表成功",payload)


@router.get("/detail")
async def get_news_detail(
        news_id:int=Query(...,alias="id"),#前端发的是 ?id=xxx，所以用 alias 接收
        db:AsyncSession=Depends(get_db)
):
    news_detail=await news.get_news_detail(db,news_id)
    if news_detail is None:
        return error_response("新闻不存在",404)

    views_res=await news.increase_news_views(db,news_detail.id)
    if not views_res:
        return error_response("更新新闻浏览量失败",500)

    related_news=await news.get_related_news(db,news_detail.id,news_detail.category_id)
    return success_response("success",{
        "id":news_detail.id,
        "title":news_detail.title,
        "content":news_detail.content,
        "image":news_detail.image,
        "author":news_detail.author,
        "publishTime":news_detail.publish_time.strftime("%Y-%m-%d %H:%M"),
        "categoryId":news_detail.category_id,
        "views":news_detail.views,
        "relatedNews":related_news
    })
