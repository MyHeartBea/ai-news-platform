import asyncio

import httpx

from config.ai_conf import EMBEDDING_CONFIG
BATCH_SIZE=10

async def _embed_batch(client:httpx.AsyncClient,texts:list[str])->list[list[float]]:
    #单批次小于等于10条,失败重试两次，共三次机会
    url=f"{EMBEDDING_CONFIG['base_url'].rstrip('/')}/embeddings"
    headers={"Authorization":f"Bearer {EMBEDDING_CONFIG['api_key']}"}
    body={"model":EMBEDDING_CONFIG["model"],"input":texts}

    last_err=None
    for attempt in range(3):
        try:
            resp=await client.post(url,json=body,headers=headers)
            if resp.status_code==200:
                data=resp.json()["data"]
                data.sort(key=lambda item:item["index"])
                return [item["embedding"] for item in data]
            last_err=RuntimeError(f"HTTP {resp.status_code}: {resp.text[:200]}")
        except httpx.HTTPError as exc:
            last_err=exc
        if attempt < 2:
            await asyncio.sleep(1)
    raise RuntimeError(f"embedding 调用失败: {last_err}")


async def embed_texts(texts:list[str])->list[list[float]]:
    #把文本转换成向量,返回顺序必须与入参一一对应
    if not texts:
        return []
    async with httpx.AsyncClient(timeout=30) as client:
        result:list[list[float]]=[]
        for i in range(0,len(texts),BATCH_SIZE):
            batch=texts[i:i+BATCH_SIZE]
            result.extend(await _embed_batch(client,batch))
        return result



