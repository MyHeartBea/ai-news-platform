import chromadb
from chromadb import Settings

_client=chromadb.PersistentClient(
    path="./data/chroma",
    settings=Settings(anonymized_telemetry=True)
)

def get_collection():
    return _client.get_or_create_collection(
        name="news_chunks",
        metadata={"hnsw:space":"cosine"}
    )


def upsert_chunks(ids,embeddings,documents,metadatas)->None:
    get_collection().upsert(ids=ids,embeddings=embeddings,documents=documents,metadatas=metadatas)


def query(q_vec,top_k:int=5,where:dict|None=None)->dict:
    res=get_collection().query(query_embeddings=[q_vec],n_results=top_k,where=where)
    return {
        "ids":res["ids"][0],
        "distances":res["distances"][0],
        "metadatas":res["metadatas"][0],
        "documents":res["documents"][0],
    }


def delete_by_news(news_id:int)->None:
    get_collection().delete(where={"news_id":news_id})
