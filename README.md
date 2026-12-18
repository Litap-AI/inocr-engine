# InOCR Engine

**Visual OCR inspection for images and PDF documents.**

InOCR Engine is an independent application created by **Rohit Patil**, powered by [Datalab's Indra OCR](https://github.com/datalab-to/indra).

## Project links

- [Hugging Face Model repository](https://huggingface.co/Litap007/inocr-engine)
- [Hugging Face Static Space](https://huggingface.co/spaces/Litap007/Inocr-engine)

## What this site is

This repository hosts the static project landing page. It does not run OCR or receive uploaded documents. OCR processing is performed locally by the InOCR Engine application after users download and install it.

## Features

- Image and PDF OCR
- Visual text-region inspection with bounding-box overlays
- Layout diagnostics
- Markdown, TXT and JSON exports
- Local application execution

## Run locally

After downloading the application package and installing its documented dependencies:

```bash
python -m streamlit run main.py
```

## Attribution and licensing

The original InOCR Engine application code is licensed under the MIT License. Datalab's Indra OCR code, model weights, and other third-party components remain subject to their own licenses and attribution requirements. InOCR Engine is independent and is not affiliated with or endorsed by Datalab.
