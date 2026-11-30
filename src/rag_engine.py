"""Lightweight zero-dependency RAG engine over synthetic knowledge_base/ docs."""

from pathlib import Path
import re
from typing import Dict, List


class KnowledgeBaseRAG:
    def __init__(self, kb_dir: Path) -> None:
        self.kb_dir = kb_dir
        self.chunks: List[Dict[str, str]] = []
        self._load_documents()

    def _load_documents(self) -> None:
        if not self.kb_dir.exists():
            return
        for path in sorted(self.kb_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            sections = re.split(r"\n(?=## )", text)
            for idx, section in enumerate(sections):
                cleaned = section.strip()
                if cleaned:
                    first_line = cleaned.splitlines()[0].lstrip("# ").strip()
                    self.chunks.append(
                        {
                            "source": path.name,
                            "section": first_line,
                            "chunk_id": f"{path.stem}#{idx}",
                            "text": cleaned,
                        }
                    )

    @staticmethod
    def _tokenize(text: str) -> set:
        return set(re.findall(r"[a-z0-9_]+", text.lower()))

    def retrieve(self, query: str, top_k: int = 4) -> List[Dict[str, str]]:
        query_tokens = self._tokenize(query)
        scored = []
        for chunk in self.chunks:
            chunk_tokens = self._tokenize(chunk["text"])
            overlap = len(query_tokens & chunk_tokens)
            if overlap > 0:
                scored.append((overlap, chunk))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [item[1] for item in scored[:top_k]]