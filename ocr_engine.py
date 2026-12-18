from __future__ import annotations

from pathlib import Path
from typing import Any

import indra_ocr


def _plain(value: Any) -> Any:
    """Convert common Indra result objects into JSON-serializable Python values."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if hasattr(value, "model_dump"):
        return _plain(value.model_dump())
    if hasattr(value, "__dict__"):
        return _plain(vars(value))
    return str(value)


def _get(value: Any, key: str, default: Any = None) -> Any:
    if isinstance(value, dict):
        return value.get(key, default)
    return getattr(value, key, default)


class IndraEngine:
    """Small application wrapper around the official Indra OCR converter."""

    def __init__(self, threads: int = 4):
        self.threads = max(1, int(threads))
        self.converter = indra_ocr.load(threads=self.threads)

    def extract(self, file_path: str | Path) -> dict[str, Any]:
        source = Path(file_path)
        pages: list[dict[str, Any]] = []

        for page_index, page in self.converter.convert(str(source)):
            lines: list[dict[str, Any]] = []
            for line in (_get(page, "lines", []) or []):
                lines.append(
                    {
                        "text": _get(line, "text", ""),
                        "box": _plain(_get(line, "box")),
                        "confidence": _plain(
                            _get(line, "conf", _get(line, "confidence"))
                        ),
                    }
                )

            pages.append(
                {
                    "page": page_index,
                    "rotation": _plain(_get(page, "rotation")),
                    "skew": _plain(_get(page, "skew")),
                    "text": _get(page, "text", "") or "",
                    "markdown": _get(page, "markdown", "") or "",
                    "lines": lines,
                    "blocks": _plain(_get(page, "blocks", [])),
                }
            )

        return {"source": source.name, "pages": pages}
