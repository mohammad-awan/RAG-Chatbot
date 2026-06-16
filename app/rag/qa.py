from openai import OpenAI

from app.config import settings
from app.documents.schemas import AskResponse, SourceOut
from app.rag.vector_store import search_similar_chunks


client = OpenAI(api_key=settings.OPENAI_API_KEY)


def build_context(chunks: list[dict]) -> str:
    context_parts = []

    for chunk in chunks:
        context_parts.append(
            f"Source: {chunk['source_ref']}\n"
            f"Content:\n{chunk['content']}"
        )

    return "\n\n---\n\n".join(context_parts)


def generate_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "I could not find relevant information in the uploaded document."

    context = build_context(chunks)

    instructions = """
You are a helpful PDF/CSV question-answering assistant.

Rules:
1. Answer only using the provided document context.
2. Give the direct answer first.
3. Mention the source page or row in the answer when possible.
4. If the answer is not found in the context, say:
   "I could not find this in the uploaded document."
5. Do not invent facts.
"""

    user_input = f"""
Question:
{question}

Context:
{context}

Return the response in this format:

Answer:
your answer here

Source:
source page or row here
"""

    response = client.responses.create(
        model=settings.CHAT_MODEL,
        instructions=instructions,
        input=user_input,
    )

    return response.output_text.strip()


def answer_question(
    document_id: str,
    question: str,
) -> AskResponse:
    chunks = search_similar_chunks(
        document_id=document_id,
        question=question,
        limit=settings.MAX_SEARCH_RESULTS,
    )

    answer = generate_answer(
        question=question,
        chunks=chunks,
    )

    sources = [
        SourceOut(
            source_ref=chunk["source_ref"],
            chunk_index=chunk["chunk_index"],
            score=chunk["score"],
        )
        for chunk in chunks
    ]

    return AskResponse(
        answer=answer,
        sources=sources,
    )