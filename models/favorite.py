from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column

from models.users import Base


class Favorite(Base):
    """收藏表 ORM 模型"""

    __tablename__ = "favorite"
    __table_args__ = (
        Index("user_news_unique", "user_id", "news_id", unique=True),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="收藏ID")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False, comment="用户ID")
    # news 表在另一个 Base 元数据里，这里用普通整数列，数据库层已有外键约束
    news_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="新闻ID")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="收藏时间")

    def __repr__(self):
        return f"<Favorite(id={self.id}, user_id={self.user_id}, news_id={self.news_id})>"
