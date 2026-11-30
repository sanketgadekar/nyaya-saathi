"""Optional ChromaDB index. Re-created automatically when the data files change."""
import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

COLLECTION = "nyaya_kb"


class ChromaIndex:
    def __init__(self, path: str, docs, data_hash: str):
        self.client = chromadb.PersistentClient(path=path)
        self.ef = DefaultEmbeddingFunction()  # small ONNX model, no PyTorch needed
        col = None
        try:
            col = self.client.get_collection(COLLECTION, embedding_function=self.ef)
            if (col.metadata or {}).get("hash") != data_hash or col.count() != len(docs):
                self.client.delete_collection(COLLECTION)
                col = None
        except Exception:
            col = None
        if col is None:
            col = self.client.create_collection(COLLECTION, embedding_function=self.ef, metadata={"hash": data_hash})
            col.add(ids=[d.id for d in docs], documents=[d.text for d in docs],
                    metadatas=[{"kind": d.kind} for d in docs])
        self.col = col

    def search(self, query: str, n: int, kinds=None) -> list[str]:
        where = {"kind": {"$in": list(kinds)}} if kinds else None
        r = self.col.query(query_texts=[query], n_results=min(n, self.col.count()), where=where)
        return r["ids"][0] if r.get("ids") else []
