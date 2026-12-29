from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class UserRequest(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=72)


class UserUpdateRequest(BaseModel):
    bio: str = Field(min_length=1, max_length=500)


class PasswordUpdateRequest(BaseModel):
    old_password: str = Field(..., alias="oldPassword", min_length=1, max_length=72)
    new_password: str = Field(..., alias="newPassword", min_length=1, max_length=72)

    model_config = ConfigDict(populate_by_name=True)

class UserInfoBase(BaseModel):
    nickname: Optional[str]=Field(None,max_length=50,description="昵称")
    avatar:Optional[str]=Field(None,max_length=255,description="头像URL")
    gender:Optional[str]=Field(None,max_length=10,description="性别")
    bio:Optional[str]=Field(None,max_length=500,description="个人简介")


class UserInfoResponse(UserInfoBase):
    id:int
    username:str
    model_config = ConfigDict(from_attributes=True)


class UserAuthResponse(BaseModel):
    token: str
    user_info:UserInfoResponse=Field(...,alias="userInfo")

    #模型类配置
    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )
