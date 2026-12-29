from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from starlette.middleware.cors import CORSMiddleware

from config.redis_conf import redis_client
from routers import news, users, favorite, history, ai
from utils.exception import register_exception_handlers

# 默认 /docs 的 Swagger 资源走 cdn.jsdelivr.net，国内访问被拦(403)，
# HTML 打开了但 JS/CSS 加载失败 -> 白屏。所以关掉默认 docs，改用 unpkg 的资源


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时检查 Redis 连接（Redis 不可用不影响服务，缓存会自动降级为直接查库）
    try:
        await redis_client.ping()
        print("[redis] connected")
    except Exception as exc:
        print(f"[redis] unavailable, cache disabled: {exc}")
    yield
    try:
        await redis_client.aclose()
    except Exception:
        pass


app = FastAPI(docs_url=None, lifespan=lifespan)


@app.get("/docs", include_in_schema=False)
async def custom_docs():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - Swagger UI",
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css",
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],            #允许的源,开发阶段阶段允许所有源
    allow_credentials=True,         #允许携带cookie
    allow_methods=["*"],            #允许的请求方法
    allow_headers=["*"],            #允许的请求头

)
#注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)
app.include_router(ai.router)
#注册全局异常处理器
register_exception_handlers(app)
