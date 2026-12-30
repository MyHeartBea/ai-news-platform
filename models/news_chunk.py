from datetime import datetime
from sqlalchemy import UniqueConstraint, Integer, Text, DateTime
from sqlalchemy.orm import Mapped,mapped_column
from models.users import Base


class NewsChunk(Base):
    #新闻分块表,一行=一篇新闻里的一个片段
    __tablename__="news_chunk"
    __table_args__ = (
        UniqueConstraint("news_id","chunk_index",name="uk_news_chunk"),
    )
    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True,comment="分块ID")
    # news 表在另一个 Base 元数据里，这里用普通整数列，数据库层已有外键约束
    news_id:Mapped[int]=mapped_column(Integer,nullable=False,index=True,comment="所属新闻ID")
    chunk_index:Mapped[int]=mapped_column(Integer,nullable=False,comment="第几块,从0开始")
    content:Mapped[str]=mapped_column(Text,nullable=False,comment="分块正文")
    char_count:Mapped[int]=mapped_column(Integer,nullable=False,comment="分块字数")
    created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.now,comment="创建时间")

    def __repr__(self):
        return f"NewsChunk(id={self.id}, news_id={self.news_id}, chunk_index={self.chunk_index})"
