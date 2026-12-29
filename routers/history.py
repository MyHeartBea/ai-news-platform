from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud import history as history_crud
from crud import news as news_crud
from models.users import User
from schemas.history import HistoryRequest
from utils.auth import get_current_user
from utils.response import success_response, error_response

router = APIRouter(prefix="/api/history", tags=["history"])


@router.post("/add")
async def add_history(
        history_data: HistoryRequest,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    news_detail = await news_crud.get_news_detail(db, history_data.news_id)
    if news_detail is None:
        return error_response("新闻不存在", 404)
    record = await history_crud.add_history(db, current_user.id, history_data.news_id)
    return success_response("添加浏览历史成功", {"id": record.id, "newsId": record.news_id})


@router.get("/list")
async def get_history_list(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    items = await history_crud.get_history_list(db, current_user.id)
    return success_response("获取浏览历史成功", {"list": items, "total": len(items)})


@router.delete("/delete/{news_id}")
async def delete_history(
        news_id: int,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    await history_crud.delete_history(db, current_user.id, news_id)
    return success_response("删除浏览历史成功")


@router.delete("/clear")
async def clear_history(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
):
    count = await history_crud.clear_history(db, current_user.id)
    return success_response("清空浏览历史成功", {"count": count})
