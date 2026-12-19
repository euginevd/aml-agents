"""A local stand-in for the Bedrock Knowledge Base: the same knowledge/ files, split by heading, ranked by word
overlap. Good enough to test retrieval wiring and evals; relevance in AWS comes from Bedrock."""

import os
import re
from functools import cache
from pathlib import Path
from typing import Any

WORD = re.compile(r"[a-z0-9$]+")
STOP = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "to",
    "in",
    "on",
    "for",
    "is",
    "are",
    "be",
    "it",
    "with",
    "by",
    "as",
    "at",
    "that",
    "this",
    "from",
    "what",
    "how",
    "when",
    "does",
}


def knowledge_dir() -> Path:
    if env := os.environ.get("AML_KNOWLEDGE_DIR"):
        return Path(env)
    for parent in Path(__file__).resolve().parents:
        if (parent / "knowledge").is_dir():
            return parent / "knowledge"
    raise FileNotFoundError("knowledge/ not found; set AML_KNOWLEDGE_DIR")


def _words(text: str) -> set[str]:
    return set(WORD.findall(text.lower())) - STOP


@cache
def passages(root: str) -> list[dict[str, Any]]:
    out = []
    for path in sorted(Path(root).rglob("*.md")):
        if path.name == "README.md":
            continue
        doc = path.relative_to(root).as_posix()
        title, section, buf = "", "", list[str]()
        for line in [*path.read_text().splitlines(), "## end"]:
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("## "):
                text = "\n".join(buf).strip()
                if text:
                    out.append({"doc": doc, "section": section or title, "text": text})
                section, buf = line[3:].strip(), []
            else:
                buf.append(line)
    return out


class LocalKnowledgeBase:
    def __init__(self, root: Path | None = None) -> None:
        self.root = str(root or knowledge_dir())

    def search(self, query: str, k: int) -> list[dict[str, Any]]:
        q = _words(query)
        scored = []
        for p in passages(self.root):
            words = _words(p["section"] + " " + p["doc"] + " " + p["text"])
            score = len(q & words) / (len(q) or 1)
            if score > 0:
                scored.append(p | {"score": round(score, 3)})
        scored.sort(key=lambda p: (-p["score"], p["doc"], p["section"]))
        return scored[:k]
