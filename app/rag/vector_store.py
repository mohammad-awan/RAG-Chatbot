import chromadb

from app.config import settings
from app.rag.embeddings import create_embedding, create_embeddings


client = chromadb.PersistentClient(path=settings.CHROMA_DIR)

collection = client.get_or_create_collection(
    name="document_chunks"
)


def delete_existing_document_chunks(document_id: str) -> None:
    try:
        collection.delete(
            where={"document_id": document_id}
        )
    except Exception:
        pass


def store_document_chunks(
    document_id: str,
    chunks: list[dict],
) -> None:
    if not chunks:
        return

    delete_existing_document_chunks(document_id)

    texts = [chunk["content"] for chunk in chunks]
    embeddings = create_embeddings(texts)

    ids = []
    metadatas = []

    for chunk in chunks:
        ids.append(f"{document_id}_{chunk['chunk_index']}")

        metadatas.append(
            {
                "document_id": document_id,
                "source_ref": chunk.get("source_ref") or "",
                "chunk_index": int(chunk["chunk_index"]),
            }
        )

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )


def search_similar_chunks(
    document_id: str,
    question: str,
    limit: int = 5,
) -> list[dict]:
    question_embedding = create_embedding(question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=limit,
        where={"document_id": document_id},
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    chunks = []

    for content, metadata, distance in zip(documents, metadatas, distances):
        chunks.append(
            {
                "content": content,
                "source_ref": metadata.get("source_ref"),
                "chunk_index": int(metadata.get("chunk_index", 0)),
                "score": float(distance),
            }
        )

    return chunks