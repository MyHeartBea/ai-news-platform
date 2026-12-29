from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud import favorite as favorite_crud
from crud import news as news_crud
from models.users import User
from schemas.favorite import FavoriteRequest
from utils.auth import get_current_user
from utils.response import success_response, error_response

router = APIRouter(prefix="/api/favorite", tags=["favorite"])


@router.get("/check")
async def check_favorite(
        news_id: int = Query(..., alias="newsId", ge=1),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    is_fav = await favorite_crud.is_favorite(db, current_user.id, news_id)
    return success_response("获取收藏状态成功", {"isFavorite": is_fav})


@router.post("/add")
async def add_favorite(
        favorite_data: FavoriteRequest,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    news_detail = await news_crud.get_news_detail(db, favorite_data.news_id)
    if news_detail is None:
        return error_response("新闻不存在", 404)
    favorite = await favorite_crud.add_favorite(db, current_user.id, favorite_data.news_id)
    return success_response("收藏成功", {"id": favorite.id, "newsId": favorite.news_id})


@router.delete("/remove")
async def remove_favorite(
        news_id: int = Query(..., alias="newsId", ge=1),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    await favorite_crud.remove_favorite(db, current_user.id, news_id)
    return success_response("取消收藏成功")


@router.delete("/clear")
async def clear_favorites(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    count = await favorite_crud.clear_favorites(db, current_user.id)
    return success_response("清空收藏成功", {"count": count})


@router.get("/list")
async def get_favorite_list(
        page: int = Query(1, ge=1),
        page_size: int = Query(10, alias="pageSize", ge=1, le=100),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size
    items, total = await favorite_crud.get_favorite_list(db, current_user.id, offset, page_size)
    return success_response("获取收藏列表成功", {
        "list": items,
        "total": total,
        "hasMore": offset + len(items) < total,
    })
