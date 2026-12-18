from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageOps


def bbox_values(value: Any) -> tuple[float, float, float, float] | None:
    """Read Indra's [x0, y0, x1, y1] image-pixel box safely."""
    if isinstance(value, dict):
        value = value.get("bbox", value.get("box", value.get("coordinates")))
    if not isinstance(value, (list, tuple)) or len(value) < 4:
        return None
    try:
        coords = [float(v) for v in value[:4]]
    except (TypeError, ValueError):
        return None
    x0, y0, x1, y1 = coords
    if x1 <= x0 or y1 <= y0:
        return None
    return x0, y0, x1, y1


def source_page_image(result: dict[str, Any], page: dict[str, Any]) -> Image.Image:
    """Reopen the original image or render the matching PDF page at 200 DPI."""
    raw = result.get("_source_bytes")
    if not raw:
        raise ValueError(
            "The original upload is no longer available in this session. "
            "Re-upload the file and run OCR again."
        )
    suffix = str(result.get("_source_suffix") or Path(result.get("source", "")).suffix).lower()
    page_index = int(page.get("page", 0) or 0)
    if suffix == ".pdf":
        try:
            import pypdfium2 as pdfium
        except ImportError as exc:
            raise RuntimeError(
                "PDF preview requires pypdfium2. Install it with: "
                "python -m pip install pypdfium2"
            ) from exc
        pdf = pdfium.PdfDocument(raw)
        try:
            if page_index < 0 or page_index >= len(pdf):
                page_index = 0
            bitmap = pdf[page_index].render(scale=200 / 72)
            return bitmap.to_pil().convert("RGB")
        finally:
            pdf.close()
    image = Image.open(BytesIO(raw))
    try:
        if getattr(image, "n_frames", 1) > 1:
            image.seek(min(max(page_index, 0), image.n_frames - 1))
        return ImageOps.exif_transpose(image.copy()).convert("RGB")
    finally:
        image.close()


def draw_overlay(
    source: Image.Image,
    regions: list[dict[str, Any]],
    kind: str,
    selected: int | None,
) -> Image.Image:
    """Draw line or block rectangles using source-image pixel coordinates."""
    overlay = source.copy()
    draw = ImageDraw.Draw(overlay)
    width, height = overlay.size
    for index, region in enumerate(regions):
        raw_box = region.get("box") if kind == "line" else region.get("bbox")
        box = bbox_values(raw_box)
        if box is None:
            continue
        x0, y0, x1, y1 = box
        x0 = max(0, min(width - 1, int(round(x0))))
        y0 = max(0, min(height - 1, int(round(y0))))
        x1 = max(0, min(width - 1, int(round(x1))))
        y1 = max(0, min(height - 1, int(round(y1))))
        if x1 <= x0 or y1 <= y0:
            continue
        active = index == selected
        color = "#ff5b5b" if kind == "line" else "#13a66b"
        if active:
            color = "#ffb000"
        draw.rectangle((x0, y0, x1, y1), outline=color, width=5 if active else 3)
        label = f"{index + 1}"
        text_box = draw.textbbox((0, 0), label)
        label_w = text_box[2] - text_box[0] + 8
        label_h = text_box[3] - text_box[1] + 6
        label_y = max(0, y0 - label_h)
        draw.rectangle((x0, label_y, x0 + label_w, label_y + label_h), fill=color)
        draw.text((x0 + 4, label_y + 2), label, fill="#101828")
    return overlay
