from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

import streamlit as st
from ocr_engine import IndraEngine
from visual_inspector import bbox_values, draw_overlay, source_page_image

APP_NAME = "InOCR Engine"
APP_VERSION = "0.3.0"
SUPPORTED_TYPES = ["png", "jpg", "jpeg", "webp", "bmp", "tif", "tiff", "pdf"]

st.set_page_config(
    page_title=f"{APP_NAME} | Local document intelligence",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css() -> None:
    css_path = Path(__file__).parent / "assets" / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def get_engine(threads: int) -> IndraEngine:
    return IndraEngine(threads=threads)


@st.cache_resource(show_spinner=False)
def cached_engine(threads: int) -> IndraEngine:
    return get_engine(threads)


def file_key(uploaded: Any) -> str:
    digest = hashlib.sha256(uploaded.getvalue()).hexdigest()[:16]
    return f"{uploaded.name}:{digest}"


def run_ocr(uploaded: Any, engine: IndraEngine) -> dict[str, Any]:
    suffix = Path(uploaded.name).suffix or ".bin"
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.getvalue())
            temp_path = Path(tmp.name)
        result = engine.extract(temp_path)
        source_bytes = uploaded.getvalue()
        result["source"] = uploaded.name
        result["file_size_bytes"] = len(source_bytes)
        result["_source_bytes"] = source_bytes
        result["_source_suffix"] = suffix.lower()
        return result
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def page_text(page: dict[str, Any]) -> str:
    return str(page.get("text") or page.get("markdown") or "")


def _render_visual_inspector(result: dict[str, Any], page: dict[str, Any], key_prefix: str) -> None:
    lines = page.get("lines") or []
    blocks = page.get("blocks") or []
    with st.expander("Visual OCR Inspector · View detected regions on the document", expanded=False):
        mode = st.radio(
            "Overlay type",
            ["Text lines", "Layout blocks"],
            horizontal=True,
            key=f"{key_prefix}-overlay-mode",
        )
        kind = "line" if mode == "Text lines" else "block"
        regions = lines if kind == "line" else blocks
        valid = [
            (idx, item)
            for idx, item in enumerate(regions)
            if bbox_values(item.get("box") if kind == "line" else item.get("bbox"))
        ]
        if not valid:
            st.info(f"No usable {mode.lower()} bounding boxes were returned for this page.")
            return
        option_labels = []
        option_indices = []
        for idx, item in valid:
            label = str(item.get("text", "")) if kind == "line" else str(item.get("label", "Block"))
            label = " ".join(label.split())
            if len(label) > 58:
                label = label[:55] + "..."
            option_labels.append(f"{idx + 1}. {label or ('Text line' if kind == 'line' else 'Layout region')}")
            option_indices.append(idx)
        selected_option = st.selectbox(
            "Select a region to highlight",
            options=list(range(len(valid))),
            format_func=lambda i: option_labels[i],
            key=f"{key_prefix}-{kind}-selection",
        )
        selected_index = option_indices[selected_option]
        try:
            original = source_page_image(result, page)
            annotated = draw_overlay(original, regions, kind, selected_index)
        except Exception as exc:
            st.error(f"Could not render the document preview: {type(exc).__name__}: {exc}")
            return
        original_col, overlay_col = st.columns(2, gap="medium")
        with original_col:
            st.caption("Original document")
            st.image(original, use_container_width=True)
        with overlay_col:
            st.caption("Detected regions · selected region highlighted in amber")
            st.image(annotated, use_container_width=True)
        selected = regions[selected_index]
        coords = bbox_values(selected.get("box") if kind == "line" else selected.get("bbox"))
        if kind == "line":
            st.markdown(f"**Selected text:** {selected.get('text') or 'No text returned'}")
            confidence = selected.get("confidence")
            st.caption(
                f"Confidence: {confidence if confidence is not None else 'Not reported'} · "
                f"Bounding box: {list(coords) if coords else 'Unavailable'}"
            )
        else:
            st.markdown(f"**Region type:** {selected.get('label') or 'Unlabelled'}")
            st.markdown(f"**Detected content:** {selected.get('text') or 'No text returned'}")
            st.caption(f"Bounding box: {list(coords) if coords else 'Unavailable'}")
        st.caption("Coordinates are measured in pixels from the top-left corner of the source page.")


def render_page_details(page: dict[str, Any], key_prefix: str, result: dict[str, Any]) -> None:
    lines = page.get("lines") or []
    text = page_text(page)

    _render_visual_inspector(result, page, key_prefix)
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.markdown("#### Recognized text")
        st.text_area(
            "Extracted text",
            value=text,
            height=300,
            key=f"{key_prefix}-text",
            label_visibility="collapsed",
        )
        st.download_button(
            "↓  Download page text",
            data=text.encode("utf-8"),
            file_name=f"page_{page.get('page', 0)}.txt",
            mime="text/plain",
            key=f"{key_prefix}-page-txt",
            use_container_width=True,
        )
    with right:
        st.markdown("#### OCR statistics")
        st.metric("Detected text lines", len(lines))
        st.markdown(
            f"""
            <div class="detail-panel">
              <div class="detail-row"><span>Page</span><strong>{page.get('page', 'N/A')}</strong></div>
              <div class="detail-row"><span>Rotation</span><strong>{page.get('rotation') if page.get('rotation') is not None else 'Not reported'}</strong></div>
              <div class="detail-row"><span>Skew</span><strong>{page.get('skew') if page.get('skew') is not None else 'Not reported'}</strong></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("Advanced OCR diagnostics"):
            st.caption(
                "These technical details are optional. Line-level data shows each detected text line "
                "and its position (bounding-box coordinates) in the source image. Layout blocks "
                "represent larger detected regions, such as headings or grouped content, when the "
                "OCR engine provides them. Use the Visual OCR Inspector above to see these boxes "
                "drawn directly on the original page."
            )
            st.markdown("**Line-level output and coordinates**")
            st.json(lines, expanded=False)
            st.markdown("**Detected layout blocks**")
            blocks = page.get("blocks") or []
            st.caption(f"{len(blocks)} layout block(s) returned by the OCR engine.")
            st.json(blocks, expanded=False)
            st.markdown("**Page rotation and skew**")
            st.json({"rotation": page.get("rotation"), "skew": page.get("skew")})

        with st.expander("Markdown output"):
            st.caption("Structured reading-order representation returned by the OCR engine.")
            st.code(str(page.get("markdown") or ""), language="markdown")


def render_result(result: dict[str, Any], key_prefix: str) -> None:
    pages = result.get("pages") or []
    if not pages:
        st.warning("The OCR engine returned no pages for this file.")
        return

    st.markdown(
        f"""
        <div class="result-heading">
          <div><div class="eyebrow">OCR RESULT</div><div class="result-filename">{result.get('source', 'Document')}</div></div>
          <div class="result-meta">{len(pages)} page(s)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if len(pages) == 1:
        render_page_details(pages[0], key_prefix, result)
    else:
        tabs = st.tabs([f"Page {p.get('page', i)}" for i, p in enumerate(pages)])
        for tab, page in zip(tabs, pages):
            with tab:
                render_page_details(page, f"{key_prefix}-{page.get('page', 0)}", result)


def main() -> None:
    load_css()

    if "ocr_results" not in st.session_state:
        st.session_state.ocr_results = {}
    if "last_error" not in st.session_state:
        st.session_state.last_error = None

    with st.sidebar:
        st.markdown(
            """
            <div class="brand-lockup">
              <div class="brand-symbol">I</div>
              <div><div class="brand-name">InOCR</div><div class="brand-subtitle">ENGINE</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("---")
        st.markdown('<div class="sidebar-label">WORKSPACE</div>', unsafe_allow_html=True)
        st.markdown("**Document recognition**")
        st.caption("Extract text from public information boards, scanned pages and documents.")
        st.markdown("---")
        st.markdown('<div class="sidebar-label">LOCAL RUNTIME</div>', unsafe_allow_html=True)
        threads = st.slider("CPU threads", min_value=1, max_value=8, value=4)
        st.markdown(
            """
            <div class="runtime-card">
              <div class="runtime-dot"></div>
              <div><strong>Local inference</strong><br><span>ONNX Runtime · CPU</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(
            "First run: model weights download to this computer if not already cached. "
            "The loaded model is reused for subsequent images; later launches reuse the local cache."
        )
        st.markdown("---")
        st.markdown('<div class="sidebar-label">ABOUT</div>', unsafe_allow_html=True)
        st.caption(f"Version {APP_VERSION}")
        st.markdown("**Created by Rohit Patil**")
        st.caption("OCR technology: Datalab's Indra OCR.")
        st.caption("Independent application. Not affiliated with Datalab.")

    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">DOCUMENT INTELLIGENCE WORKSPACE</div>
          <h1>Turn documents into <span>structured text.</span></h1>
          <p>Run lightweight OCR locally on public information boards, scanned documents and images.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_files = st.file_uploader(
        "Choose documents",
        type=SUPPORTED_TYPES,
        accept_multiple_files=True,
        label_visibility="collapsed",
        help="Supported formats: PNG, JPG, WEBP, BMP, TIFF and PDF.",
    )

    st.markdown(
        """
        <div class="upload-hint">
          <strong>Upload board images or PDF documents</strong>
          <span>PNG · JPG · WEBP · BMP · TIFF · PDF &nbsp; / &nbsp; Files are processed locally</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if uploaded_files:
        total_bytes = sum(len(item.getvalue()) for item in uploaded_files)
        c1, c2, c3 = st.columns([1, 1, 1])
        c1.metric("Selected files", len(uploaded_files))
        c2.metric("Combined size", f"{total_bytes / (1024 * 1024):.2f} MB")
        c3.metric("Runtime", "CPU / ONNX")

        with st.expander("Selected files", expanded=False):
            for item in uploaded_files:
                st.write(f"• {item.name}  ·  {len(item.getvalue()) / 1024:.1f} KB")

        process_col, clear_col = st.columns([1, 5])
        process_clicked = process_col.button(
            "Run OCR",
            type="primary",
            use_container_width=True,
            key="run-ocr",
        )
        clear_clicked = clear_col.button(
            "Clear results",
            use_container_width=False,
            key="clear-results",
        )

        if clear_clicked:
            st.session_state.ocr_results = {}
            st.session_state.last_error = None
            st.rerun()

        if process_clicked:
            st.session_state.last_error = None
            try:
                with st.spinner(
                    "Initialising OCR engine. On the first run, model weights may need to download; "
                    "later runs reuse the local cache..."
                ):
                    engine = cached_engine(threads)
                progress = st.progress(0, text="Preparing documents...")
                for index, uploaded in enumerate(uploaded_files):
                    key = file_key(uploaded)
                    try:
                        progress.progress(index / len(uploaded_files), text=f"Processing {uploaded.name}...")
                        with st.spinner(f"Recognizing {uploaded.name}..."):
                            st.session_state.ocr_results[key] = run_ocr(uploaded, engine)
                    except Exception as exc:
                        st.session_state.last_error = f"{uploaded.name}: {type(exc).__name__}: {exc}"
                    progress.progress((index + 1) / len(uploaded_files), text=f"Processed {index + 1} of {len(uploaded_files)}")
                progress.empty()
            except Exception as exc:
                st.session_state.last_error = f"{type(exc).__name__}: {exc}"

        if st.session_state.last_error:
            st.error(f"OCR processing issue: {st.session_state.last_error}")

    current_results = list(st.session_state.ocr_results.values())
    if current_results:
        st.markdown(
            '<div class="section-heading"><div><div class="eyebrow">WORKSPACE OUTPUT</div><h2>Recognition results</h2></div></div>',
            unsafe_allow_html=True,
        )
        total_pages = sum(len(r.get("pages") or []) for r in current_results)
        total_lines = sum(len(p.get("lines") or []) for r in current_results for p in r.get("pages") or [])
        m1, m2, m3 = st.columns(3)
        m1.metric("Processed documents", len(current_results))
        m2.metric("Pages recognized", total_pages)
        m3.metric("Detected text lines", total_lines)

        for i, result in enumerate(current_results):
            with st.container(border=True):
                render_result(result, f"result-{i}")

        combined_text = "\n\n".join(
            f"### {r.get('source', 'Document')}\n" +
            "\n\n".join(page_text(p) for p in r.get("pages") or [])
            for r in current_results
        )
        export_results = [
            {key: value for key, value in result.items() if not key.startswith("_")}
            for result in current_results
        ]
        combined_json = json.dumps(export_results, ensure_ascii=False, indent=2, default=str).encode("utf-8")
        d1, d2 = st.columns(2)
        d1.download_button(
            "↓  Export all results · JSON",
            data=combined_json,
            file_name="inocr_engine_results.json",
            mime="application/json",
            use_container_width=True,
        )
        d2.download_button(
            "↓  Export all results · TXT",
            data=combined_text.encode("utf-8"),
            file_name="inocr_engine_results.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.markdown(
            """
            <div class="empty-state">
              <div class="empty-icon">↥</div>
              <h3>Your workspace is ready</h3>
              <p>Upload one or more files, then run OCR to see extracted text, page details and structured output here.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="footer-note">InOCR ENGINE · Local-first document recognition · Always verify critical names, dates and financial amounts against the source.</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
