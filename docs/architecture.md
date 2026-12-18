# Architecture

## Application flow

```text
Streamlit UI (main.py)
       |
       v
Temporary upload file
       |
       v
IndraEngine (ocr_engine.py)
       |
       v
indra_ocr.load(threads=N)
       |
       v
Indra converter / ONNX Runtime
       |
       v
Page results: text, Markdown, lines, boxes, layout blocks
       |
       v
Streamlit result panels + JSON/TXT export
```

## Design boundaries

- `main.py` owns presentation, session state, upload lifecycle and exports.
- `ocr_engine.py` is the adapter around the official Indra Python API.
- `assets/styles.css` owns visual styling.
- Indra itself owns detection, script recognition, orientation and document conversion.

The application deliberately does not reimplement OCR or claim that the UI's line count represents recognition accuracy.

## Model lifecycle and caching

The Streamlit interface uses `st.cache_resource` to retain the `IndraEngine` instance for a given CPU-thread configuration. The first initialisation downloads model assets only when they are absent from the local model cache. The same in-memory converter is reused for subsequent files while the Streamlit process remains active. Model assets persist in the local cache across application restarts. Changing the CPU-thread setting or clearing Streamlit's resource cache can trigger engine reinitialisation.

## User-facing diagnostics

Recognized text and basic OCR statistics are the primary output. Line coordinates, layout blocks, rotation/skew metadata and Markdown are grouped into expandable sections so that advanced details remain available without overwhelming ordinary users.

## Visual OCR Inspector (v0.3.0)

The interface retains the original uploaded bytes in Streamlit session memory after OCR so it can display the exact source page alongside an annotated preview. `visual_inspector.py` renders image uploads with Pillow and PDF pages with pypdfium2 at 200 DPI. Indra line boxes (`x0, y0, x1, y1`) and layout block `bbox` values are interpreted as image-pixel coordinates. Users can switch between line and block overlays and select a region to highlight it and inspect its associated text, label, confidence and coordinates. Source bytes are excluded from JSON exports.
