
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

KNOWLEDGE_BASE = (
    PROJECT_ROOT
    / "docs"
    / "knowledge_base"
)


def load_document(file_path: Path) -> str:
    """Read a text document."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    return file_path.read_text(encoding="utf-8")


def chunk_document(text: str) -> list[str]:
    """Split a document into meaningful paragraph chunks."""

    chunks = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    return chunks


def load_knowledge_base() -> list[dict]:
    """Load documents and create chunks with metadata."""

    documents = []

    for file_path in KNOWLEDGE_BASE.glob("*.txt"):
        content = load_document(file_path)
        chunks = chunk_document(content)

        for index, chunk in enumerate(chunks):
            documents.append({
                "source": file_path.name,
                "chunk_id": index,
                "text": chunk
            })

    return documents
