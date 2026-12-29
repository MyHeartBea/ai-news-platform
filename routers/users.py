from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.functions import user
from starlette import status

from crud import users
from config.db_conf import get_db
from models.users import User
from schemas.users import UserRequest, UserInfoResponse, UserAuthResponse, UserUpdateRequest, PasswordUpdateRequest
from utils import security
from utils.auth import get_current_user
from utils.response import success_response

router=APIRouter(prefix="/api/user",tags=["user"])

@router.post("/register")
async def register(user_data: UserRequest,db:AsyncSession=Depends(get_db)):
    existing_user=await users.get_user_by_username(db,user_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="用户已存在")
    user=await users.create_user(db,user_data)
    token=await users.create_token(db,user.id)
    #把 ORM 对象转成 Pydantic 响应模型，再由 success_response 统一输出
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return success_response(message="注册成功", data=response_data)

@router.post("/login")
async def login(user_data: UserRequest,db:AsyncSession=Depends(get_db)):
    user=await users.authenticate_user(db,user_data.username,user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="密码或用户名错误!")
    token=await users.create_token(db,user.id)
    response_data = UserAuthResponse(token=token,user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功！", data=response_data)


@router.get("/info")
async def get_user_info(current_user:User=Depends(get_current_user)):
    # current_user 由 utils.auth.get_current_user 校验 token 后拿到
    return success_response(message="获取用户信息成功", data=UserInfoResponse.model_validate(current_user))


@router.put("/update")
async def update_user_info(
        user_data:UserUpdateRequest,
        current_user:User=Depends(get_current_user),
        db:AsyncSession=Depends(get_db)
):
    user=await users.update_user_bio(db,current_user,user_data.bio)
    return success_response(message="更新个人简介成功", data=UserInfoResponse.model_validate(user))


@router.put("/password")
async def update_password(
        password_data:PasswordUpdateRequest,
        current_user:User=Depends(get_current_user),
        db:AsyncSession=Depends(get_db)
):
    if not security.varify_password(password_data.old_password, current_user.password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误")
    await users.update_user_password(db, current_user, password_data.new_password)
    return success_response(message="密码修改成功")

@router.get("/info")
async def get_user_info(user_id,db:AsyncSession=Depends(get_db)):
    #获取用户详细信息逻辑
    return success_response(message="获取用户信息成功")

