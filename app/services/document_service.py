from app.services.vectorstore import document_name_of, get_vector_store


def list_documents() -> list[dict]:
    """
    List indexed documents with their page and chunk counts.
    """
    data = get_vector_store().get(include=["metadatas"])

    summary: dict[str, dict] = {}

    for metadata in data["metadatas"]:
        name = document_name_of(metadata)

        entry = summary.setdefault(
            name,
            {"document_name": name, "pages": set(), "chunks": 0},
        )
        entry["chunks"] += 1

        if "page" in metadata:
            entry["pages"].add(metadata["page"])

    return [
        {
            "document_name": entry["document_name"],
            "pages": len(entry["pages"]),
            "chunks": entry["chunks"],
        }
        for entry in summary.values()
    ]
