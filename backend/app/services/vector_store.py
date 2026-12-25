
import time
import random
from functools import lru_cache

from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document
from langchain.embeddings import init_embeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

from app.core.config import settings


# RETRY WRAPPER FOR EMBEDDINGS
class RetryEmbeddings(Embeddings):

    def __init__(
        self,
        base_embeddings: Embeddings,
        max_retries: int = 5,
    ):
        self.base = base_embeddings
        self.max_retries = max_retries

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed_with_retry(
            self.base.embed_documents, texts
        )

    def embed_query(self, text: str) -> list[float]:
        return self._embed_with_retry(
            self.base.embed_query, text
        )

    def _embed_with_retry(self, func, *args):

        for attempt in range(self.max_retries):
            try:
                return func(*args)

            except Exception as e:

                error = str(e).lower()

                retryable = any(
                    term in error
                    for term in [
                        "429",
                        "resource exhausted",
                        "500",
                        "503",
                        "504",
                    ]
                )

                if not retryable or attempt == self.max_retries - 1:
                    raise

                wait_time = (2 ** attempt) + random.uniform(0, 1)

                print(
                    f"Embedding retry in {wait_time:.1f}s "
                    f"(Attempt {attempt + 1}/{self.max_retries})"
                )

                time.sleep(wait_time)

        raise RuntimeError("Max retries exceeded")


# EMBEDDING MODEL
@lru_cache(maxsize=1)
def get_embedding_model() -> Embeddings:

    provider, _, model_name = settings.embedding_model.partition(":")

    if not provider or not model_name:
        raise ValueError(
            f"Invalid embedding model: {settings.embedding_model}"
        )

    kwargs = {}

    if provider in ["google_genai", "google-genai"]:
        kwargs["api_key"] = settings.google_api_key

    elif provider == "openai":
        kwargs["api_key"] = settings.openai_api_key

    base_model = init_embeddings(
        model_name,
        provider=provider,
        **kwargs,
    )

    return RetryEmbeddings(base_model, max_retries=5)


# QDRANT CLIENT
@lru_cache(maxsize=1)
def get_qdrant_client() -> QdrantClient:

    return QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
        timeout=60.0,
    )


# COLLECTION NAME
def get_collection_name(user_id: str) -> str:

    safe_id = "".join(
        c for c in user_id
        if c.isalnum() or c == "_"
    ).lower()

    return f"doc_qa_{safe_id}"


# CHECK COLLECTION
def collection_exists(user_id: str) -> bool:

    client = get_qdrant_client()
    collection_name = get_collection_name(user_id)

    return client.collection_exists(collection_name)


def create_vector_store(chunks: list[Document], user_id: str) -> QdrantVectorStore:
    try:
        embeddings = get_embedding_model()
        collection_name = get_collection_name(user_id)
        client = get_qdrant_client()

        if client.collection_exists(collection_name):
            print(f"Adding to existing collection: {collection_name}")
            vector_store = QdrantVectorStore(
                client=client,
                collection_name=collection_name,
                embedding=embeddings,
            )
            vector_store.add_documents(chunks)
        else:
            print(f"Creating new collection: {collection_name}")
            
            vector_store = QdrantVectorStore.from_documents(
                documents=chunks,
                embedding=embeddings,
                url=settings.qdrant_url,
                api_key=settings.qdrant_api_key,
                collection_name=collection_name,
            )

        # Index banayein taake delete kaam kare
        try:
            client.create_payload_index(
                collection_name=collection_name,
                field_name="metadata.source", 
                field_schema="keyword",
            )
        except Exception:
            pass

        print("Vector store creation completed successfully!")
        return vector_store

    except Exception as e:
        print(f"Vector store creation failed: {type(e).__name__}: {e}")
        raise
    

# LOAD EXISTING VECTOR STORE
def load_vector_store(user_id: str) -> QdrantVectorStore:

    embeddings = get_embedding_model()
    collection_name = get_collection_name(user_id)

    return QdrantVectorStore(
        client=get_qdrant_client(),
        collection_name=collection_name,
        embedding=embeddings,
    )
