from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def success_response(message: str = "success", data: Any = None) -> JSONResponse:
    #统一成功响应：Pydantic/ORM/日期等都能被 jsonable_encoder 正确序列化
    content = {
        "code": 200,
        "message": message,
        "data": data
    }
    return JSONResponse(content=jsonable_encoder(content))


def error_response(message: str = "error", code: int = 400, data: Any = None) -> JSONResponse:
    #统一错误响应：HTTP 状态码与 code 一致，前端可从 error.response.data.message 取提示
    content = {
        "code": code,
        "message": message,
        "data": data
    }
    return JSONResponse(status_code=code, content=jsonable_encoder(content))


#兼容原来的拼写，已有调用不用改名
suceess_response = success_response
