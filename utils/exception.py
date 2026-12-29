import traceback

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette import status
from starlette.exceptions import HTTPException as StarletteHTTPException

# 开发模式：在 data 里返回详细错误信息；生产模式：data 为 None，只给用户简洁提示
DEBUG_MODE = True  # 教学项目保持开启


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """处理 HTTPException（包括 FastAPI 主动抛出的、以及路由不存在的 404/405）"""
    # 业务异常由代码主动抛出，data 保持 None，不向外泄漏内部信息
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "message": exc.detail,
            "data": None,
        },
    )


async def integrity_error_handler(request: Request, exc: IntegrityError):
    """处理数据库完整性约束错误（唯一键冲突、外键不存在等）"""
    error_msg = str(exc.orig)

    # 按约束名称判断具体错误类型，给前端可读的提示
    lowered = error_msg.lower()
    if "username" in lowered and ("duplicate entry" in lowered or "username_unique" in lowered):
        detail = "用户名已存在"
    elif "duplicate entry" in lowered:
        detail = "数据已存在，请勿重复提交"
    elif "foreign key" in lowered:  # MySQL 原文是小写，统一转小写判断
        detail = "关联数据不存在"
    else:
        detail = "数据约束冲突，请检查输入"

    # 开发模式下附带原始错误，方便排查
    error_data = None
    if DEBUG_MODE:
        error_data = {
            "error_type": "IntegrityError",
            "error_detail": error_msg,
            "path": str(request.url),
        }

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "code": 400,
            "message": detail,
            "data": error_data,
        },
    )


async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    """处理其他 SQLAlchemy 数据库错误"""
    error_data = None
    if DEBUG_MODE:
        error_data = {
            "error_type": type(exc).__name__,
            "error_detail": str(exc),
            "traceback": traceback.format_exc(),
            "path": str(request.url),
        }

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "数据库操作失败，请稍后重试",
            "data": error_data,
        },
    )


async def general_exception_handler(request: Request, exc: Exception):
    """兜底处理所有未捕获的异常，避免向客户端裸露 Python 堆栈"""
    error_data = None
    if DEBUG_MODE:
        error_data = {
            "error_type": type(exc).__name__,
            "error_detail": str(exc),
            "traceback": traceback.format_exc(),
            "path": str(request.url),
        }

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "code": 500,
            "message": "服务器内部错误",
            "data": error_data,
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    """把上面四个处理器注册到 app 上，在 main.py 里调用一次即可"""
    # 注意：必须注册 StarletteHTTPException，FastAPI 的 HTTPException 是它的子类，能一起接住；
    # 路由不存在(404)、方法不允许(405) 也是它，否则会走默认的 {"detail": ...} 格式
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, general_exception_handler)
