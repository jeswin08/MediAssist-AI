from io import BytesIO
from pathlib import Path

from pdf2image import convert_from_bytes
from PIL import Image, ImageOps
from pypdf import PdfReader
from pytesseract import image_to_string

from app.core.config import get_settings


def ocr(image: Image.Image) -> str:
    if image.width * image.height > 16_000_000:
        raise ValueError("Image too large")
    image = ImageOps.autocontrast(ImageOps.grayscale(ImageOps.exif_transpose(image)))
    return image_to_string(image, config="--psm 6", timeout=20)


def pages(data: bytes, suffix: str) -> list[str]:
    if suffix in (".txt", ".md"):
        text = data.decode("utf-8-sig")
        return [text.split("---", 2)[-1] if text.startswith("---\n") else text]
    if suffix != ".pdf":
        return [ocr(Image.open(BytesIO(data)))]
    reader = PdfReader(BytesIO(data))
    if reader.is_encrypted or len(reader.pages) > 30:
        raise ValueError("Unsupported PDF")
    result = []
    for i, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if not text:
            image = convert_from_bytes(
                data, first_page=i, last_page=i, size=2200, timeout=20
            )[0]
            text = ocr(image)
        result.append(text)
    return result


def store(data: bytes, suffix: str) -> Path:
    from uuid import uuid4

    root = get_settings().upload_dir
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = root / (uuid4().hex + suffix)
    path.write_bytes(data)
    return path
