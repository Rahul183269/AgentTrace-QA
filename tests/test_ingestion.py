
from pathlib import Path

import pytest

from app.ingestion import (
    load_document,
    chunk_document,
    load_knowledge_base
)


def test_load_document():
    path = Path("docs/knowledge_base/company_policies.txt")

    content = load_document(path)

    assert "COMPANY REFUND POLICY" in content


def test_chunk_document():
    text = "Refund policy\n\nShipping policy\n\nWarranty policy"

    chunks = chunk_document(text)

    assert len(chunks) == 3
    assert "Refund policy" in chunks[0]


def test_chunk_document_removes_empty_chunks():
    text = "Refund policy\n\n\nShipping policy"

    chunks = chunk_document(text)

    assert len(chunks) == 2


def test_load_knowledge_base():
    documents = load_knowledge_base()

    assert len(documents) > 0

    assert all(
        "source" in document
        and "chunk_id" in document
        and "text" in document
        for document in documents
    )
