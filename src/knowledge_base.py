from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re

from sklearn.feature_extraction.text import TfidfVectorizer
import re
from sklearn.metrics.pairwise import cosine_similarity


@dataclass(frozen=True)
class Chunk:
    text: str
    source: str


def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in {".txt", ".md", ".markdown"}:
        return content.decode("utf-8", errors="replace")
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    raise ValueError(f"Unsupported file type: {suffix or 'none'}")


def chunk_text(text: str, source: str, chunk_size: int = 900,
               overlap: int = 120) -> list[Chunk]:
    if chunk_size < 1 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0.")
    cleaned = re.sub(r"\s+", " ", text).strip()
    result, start = [], 0
    while start < len(cleaned):
        end = min(len(cleaned), start + chunk_size)
        if end < len(cleaned):
            boundary = cleaned.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        piece = cleaned[start:end].strip()
        if piece:
            result.append(Chunk(piece, source))
        if end == len(cleaned):
            break
        start = max(start + 1, end - overlap)
    return result


class KnowledgeBase:
    def __init__(self, chunks=()):
        self.chunks = list(chunks)
        self.vectorizer = None
        self.matrix = None
        self._fit()

    def _fit(self):
        self.vectorizer = self.matrix = None
        if not self.chunks:
            return
        def normalize_tokens(text):
            # Lightweight normalization helps match common singular/plural forms.
            words = re.findall(r"[a-zA-Z]+", text.lower())
            normalized = []
            for word in words:
                if len(word) > 4 and word.endswith("ies"):
                    word = word[:-3] + "y"
                elif len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
                    word = word[:-1]
                normalized.append(word)
            return normalized

        vectorizer = TfidfVectorizer(
            tokenizer=normalize_tokens, token_pattern=None,
            stop_words="english", ngram_range=(1, 2)
        )
        try:
            self.matrix = vectorizer.fit_transform([c.text for c in self.chunks])
            self.vectorizer = vectorizer
        except ValueError:
            pass

    def add_document(self, filename: str, content: bytes) -> int:
        added = chunk_text(extract_text(filename, content), filename)
        self.chunks.extend(added)
        self._fit()
        return len(added)

    def retrieve(self, question: str, top_k: int = 3):
        if not question.strip() or self.vectorizer is None:
            return []
        query = self.vectorizer.transform([question])
        scores = cosine_similarity(query, self.matrix).ravel()
        indices = scores.argsort()[::-1][:max(1, top_k)]
        return [(self.chunks[int(i)], float(scores[int(i)]))
                for i in indices if scores[int(i)] > 0]
