import os

from sqlalchemy.ext.asyncio import AsyncSession,async_sessionmaker,create_async_engine

# 本地开发默认连本机 MySQL；容器里通过环境变量 DATABASE_URL 指向 mysql 服务
ASYNC_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+aiomysql://root:123456@localhost:3306/news_app?charset=utf8mb4",
)

#创建异步引擎
async_engine=create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,
    pool_size=10,
    max_overflow=20,
)

#创建异步会话工厂
AsyncSessionLocal=async_sessionmaker(
    bind=async_engine,
    expire_on_commit=False,
    class_=AsyncSession,
)

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
