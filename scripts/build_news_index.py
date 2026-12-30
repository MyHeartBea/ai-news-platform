"""RAG 离线索引脚本：news 表 → 切块 → 写 news_chunk → embedding → 写 Chroma。

用法（项目根目录执行，容器里跑，这样 .env / 挂载 / 依赖都是现成的）：

    docker compose exec app python -m scripts.build_news_index --rebuild
    docker compose exec app python -m scripts.build_news_index --news-id 45
    docker compose exec app python -m scripts.build_news_index --query "人工智能" --top-k 5

注意要 `python -m scripts.build_news_index`，不能直接 `python scripts/build_news_index.py`，
否则 sys.path[0] 变成 scripts/ 目录，`from config...` 会找不到包。
"""

import argparse
import asyncio
import time

from sqlalchemy import delete, select

from config.db_conf import AsyncSessionLocal, async_engine
from models.news import News
from models.news_chunk import NewsChunk
from utils.embedding import embed_texts
from utils.text_splitter import chunk_text
from utils.vector_store import delete_by_news, get_collection, query, upsert_chunks

CHUNK_SIZE = 400
CHUNK_OVERLAP = 80


async def rebuild_news(session, news: News) -> int:
    """重建一篇新闻的 chunk 与向量，返回写入的块数（幂等：先删旧，再写新）"""
    # 1) 清掉这篇新闻的旧块（MySQL）和旧向量（Chroma）
    await session.execute(delete(NewsChunk).where(NewsChunk.news_id == news.id))
    delete_by_news(news.id)

    # 2) 拼成一段完整文本再切块：标题 + 简介 + 正文
    body = f"{news.title}\n{news.description or ''}\n{news.content}"
    pieces = chunk_text(body, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
    if not pieces:
        await session.commit()
        return 0

    # 3) 每块写一行 news_chunk，块正文前面带上标题（检索命中后能一眼看出是哪篇）
    rows = []
    for i, piece in enumerate(pieces):
        content = f"标题：{news.title}\n{piece}"
        rows.append(
            NewsChunk(
                news_id=news.id,
                chunk_index=i,
                content=content,
                char_count=len(content),
            )
        )
    session.add_all(rows)
    await session.flush()  # 把 INSERT 发出去，拿到每行的自增 id（后面当 Chroma 的 id 用）

    # 4) 批量算向量（embed_texts 内部每 10 条一批），再连 id/原文/metadata 一起写 Chroma
    vectors = await embed_texts([r.content for r in rows])
    metadatas = [
        {
            "news_id": news.id,
            "chunk_index": r.chunk_index,
            "title": news.title,
            "category_id": news.category_id,
        }
        for r in rows
    ]
    upsert_chunks(
        ids=[str(r.id) for r in rows],
        embeddings=vectors,
        documents=[r.content for r in rows],
        metadatas=metadatas,
    )

    await session.commit()
    return len(rows)


async def rebuild_all() -> None:
    """全量重建：清空 news_chunk 与 Chroma 集合，再逐篇重建"""
    started = time.time()

    async with AsyncSessionLocal() as session:
        await session.execute(delete(NewsChunk))
        await session.commit()

    collection = get_collection()
    old_ids = collection.get()["ids"]
    if old_ids:
        collection.delete(ids=old_ids)

    async with AsyncSessionLocal() as session:
        news_list = (await session.execute(select(News).order_by(News.id))).scalars().all()
        total = 0
        for i, news in enumerate(news_list, 1):
            total += await rebuild_news(session, news)
            if i % 50 == 0 or i == len(news_list):
                print(f"[{i}/{len(news_list)}] chunks={total}")
        print(
            f"DONE news={len(news_list)} chunks={total} "
            f"time={time.time() - started:.1f}s chroma={get_collection().count()}"
        )


async def rebuild_one(news_id: int) -> None:
    """只重建一篇新闻（增量）"""
    async with AsyncSessionLocal() as session:
        news = await session.get(News, news_id)
        if news is None:
            print(f"news {news_id} not found")
            return
        n = await rebuild_news(session, news)
        print(f"news {news_id} rebuilt: chunks={n} chroma={get_collection().count()}")


async def run_query(question: str, top_k: int) -> None:
    """只检索不入库：把问题转成向量，查 TopK，验证索引效果"""
    vectors = await embed_texts([question])
    result = query(vectors[0], top_k=top_k)
    print(f"QUERY: {question}")
    for i, (cid, dist, meta, doc) in enumerate(
        zip(result["ids"], result["distances"], result["metadatas"], result["documents"]), 1
    ):
        title = (meta or {}).get("title", "")
        news_id = (meta or {}).get("news_id", "")
        print(f"[{i}] sim={1 - dist:.4f} news_id={news_id} title={title} id={cid}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build news RAG offline index")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--rebuild", action="store_true", help="清空后全量重建")
    group.add_argument("--news-id", type=int, help="只重建一篇新闻")
    group.add_argument("--query", type=str, help="用一句话检索 TopK 验证索引")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    if args.rebuild:
        coro = rebuild_all()
    elif args.news_id is not None:
        coro = rebuild_one(args.news_id)
    else:
        coro = run_query(args.query, args.top_k)

    async def _entry():
        try:
            await coro
        finally:
            # 先正常关闭连接池，避免解释器退出时 aiomysql 在已关闭的事件循环里报
            # "Exception ignored ... Event loop is closed" 的噪音
            await async_engine.dispose()

    asyncio.run(_entry())


if __name__ == "__main__":
    main()
