def split_long_text(
    text: str,
    source_ref: str | None,
    chunk_size: int = 1200,
    overlap: int = 150,
) -> list[dict]:
    chunks = []
    start = 0
    part = 1

    while start < len(text):
        end = start + chunk_size
        chunk_text = text[start:end].strip()

        if chunk_text:
            chunks.append(
                {
                    "content": chunk_text,
                    "source_ref": f"{source_ref}, part {part}"
                    if source_ref
                    else f"part {part}",
                }
            )

        start += chunk_size - overlap
        part += 1

    return chunks


def chunk_items(
    items: list[dict],
    chunk_size: int = 1200,
    overlap: int = 150,
) -> list[dict]:
    chunks: list[dict] = []

    buffer_texts: list[str] = []
    buffer_sources: list[str] = []

    def flush_buffer():
        if not buffer_texts:
            return

        if len(buffer_sources) == 1:
            source_ref = buffer_sources[0]
        else:
            source_ref = f"{buffer_sources[0]} to {buffer_sources[-1]}"

        chunks.append(
            {
                "content": "\n".join(buffer_texts).strip(),
                "source_ref": source_ref,
            }
        )

        buffer_texts.clear()
        buffer_sources.clear()

    for item in items:
        text = item.get("text", "").strip()
        source_ref = item.get("source_ref") or "unknown source"

        if not text:
            continue

        if len(text) > chunk_size:
            flush_buffer()

            chunks.extend(
                split_long_text(
                    text=text,
                    source_ref=source_ref,
                    chunk_size=chunk_size,
                    overlap=overlap,
                )
            )

            continue

        current_size = len("\n".join(buffer_texts))

        if current_size + len(text) > chunk_size:
            flush_buffer()

        buffer_texts.append(text)
        buffer_sources.append(source_ref)

    flush_buffer()

    for index, chunk in enumerate(chunks):
        chunk["chunk_index"] = index

    return chunks