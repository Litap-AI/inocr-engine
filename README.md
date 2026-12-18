# InOCR Engine

**A local-first OCR workspace for scanned documents and images.**

InOCR Engine is an independent application interface built around the official [Datalab Indra OCR](https://github.com/datalab-to/indra) package. It provides a visual workspace to process images and PDF documents locally, inspect detected text regions and layout blocks, and export OCR results.

> **Attribution:** InOCR Engine is an application and integration layer. The underlying OCR technology and pretrained Indra model assets are developed and maintained by Datalab and the Indra contributors. This project does not claim authorship of Indra's OCR models or original OCR implementation.

## Project links

- **Hugging Face Model repository:** https://huggingface.co/Litap007/inocr-engine
- **Hugging Face Static Space:** https://huggingface.co/spaces/Litap007/Inocr-engine

[![InOCR Engine v0.3.0](docs/main-interface.png)](https://huggingface.co/spaces/Litap007/Inocr-engine)

## Features

- Upload multiple board images and PDF documents.
- Run OCR locally using the Indra OCR package.
- Review extracted text and Markdown.
- Inspect detected text lines and layout blocks visually, overlaid on the original image or rendered PDF page.
- Select individual regions to view recognized text, coordinates and confidence when returned.
- Review OCR statistics and optional raw diagnostics.
- Export results as JSON or plain text.
- Configure CPU thread count.
- Process files through a local Streamlit interface.

## Preview

The application includes a Visual OCR Inspector that displays the original image or PDF page alongside line or layout-block overlays. Add screenshots of the running application to `docs/main-interface.png/` and update this section when preparing a visual release gallery.

## Requirements

- macOS, Linux or Windows
- Python version supported by the installed `indra-ocr` release; Python 3.12 is a practical starting point for the current dependency set
- Internet access for the initial package and model download
- CPU; a dedicated NVIDIA GPU is not required by this application integration

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/Litap-AI/inocr-engine.git
cd inocr-engine
```

### 2. Create and activate an environment

macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Launch

```bash
python -m streamlit run main.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

On the first OCR run, Indra's model assets may be downloaded to the computer running InOCR Engine if they are not already in the local cache. The Streamlit resource cache retains the initialized engine during the app process, so subsequent files can reuse it. Model assets normally remain in the local cache after restarting the app. Changing the CPU-thread setting or clearing the resource cache may trigger engine reinitialization.

## Project structure

```text
inocr-engine/
├── .github/
│   └── workflows/
├── assets/
│   ├── indra-mark.svg
│   └── styles.css
├── docs/
│   └── architecture.md
├── tests/
├── main.py
├── ocr_engine.py
├── visual_inspector.py
├── requirements.txt
├── .gitignore
├── LICENSE
├── index.html
└── README.md
```

## How it works

1. The Streamlit interface accepts image and PDF uploads.
2. Each uploaded file is written to a temporary file for the OCR engine.
3. `IndraEngine` calls `indra_ocr.load()` and reuses the loaded converter through Streamlit's resource cache.
4. The converter processes the file and returns page-level results.
5. The Visual OCR Inspector displays the source image or rendered PDF page and overlays OCR text-line or layout-block coordinates.
6. The interface displays recognized text, diagnostics and OCR statistics.
7. Users can download JSON or TXT output.

Temporary upload files are deleted after processing. The application does not intentionally persist uploaded source documents.

## Supported input formats

PNG, JPG/JPEG, WEBP, BMP, TIFF and PDF. Actual PDF and image capabilities depend on the installed Indra OCR release. PDF page previews are rendered using `pypdfium2`.

## Privacy and security

- When run locally, documents are processed by the local application and its dependencies.
- Uploaded files are temporarily written to disk for processing and deleted after each OCR call.
- OCR results remain in Streamlit session memory while the session is active.
- Do not expose the Streamlit server to a public network without authentication, access controls and a security review.
- Do not commit real public-board images, personal data, OCR output, model caches, credentials or local environment files.

The Hugging Face Static Space is a project landing page only. It does not execute OCR or receive documents for processing.

## Accuracy notice

OCR output is a machine-generated transcription, not verified ground truth. Always check critical names, dates, scheme identifiers and financial amounts against the original document. Recognition quality varies with script, image quality, handwriting, layout and document condition.

## Authorship and upstream acknowledgements

**InOCR Engine was created by Rohit Manikrao Patil.** The application interface, integration and project presentation are maintained independently.

We acknowledge **Datalab** and the **Indra OCR development team and contributors** for creating and maintaining the underlying OCR engine, recognition and layout models, pretrained assets and supporting open-source tooling.

- Original code: [Datalab / Indra OCR on GitHub](https://github.com/datalab-to/indra)
- Original model repository: [Datalab / Indra OCR on Hugging Face](https://huggingface.co/datalab-to/indra-ocr)
- Contributors: [Indra OCR contributors](https://github.com/datalab-to/indra/graphs/contributors)
- Organization: [Datalab](https://www.datalab.to/)

## Licensing

The original InOCR Engine application code is licensed under the MIT License. The upstream Indra OCR code, pretrained model weights and other third-party components retain their respective licenses and restrictions. The MIT license in this repository does not relicense upstream components.

Review the authoritative [upstream code license](https://github.com/datalab-to/indra/blob/main/LICENSE) and [upstream model license](https://huggingface.co/datalab-to/indra-ocr/blob/main/LICENSE) before redistribution, institutional deployment or commercial use.

InOCR Engine is an independent application integration. It is not the original Indra OCR model, and it is not affiliated with or endorsed by Datalab.
