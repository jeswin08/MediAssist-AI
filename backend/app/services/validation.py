from io import BytesIO

from fastapi import HTTPException
from PIL import Image
from pypdf import PdfReader


def validate(data: bytes, ext: str) -> None:
    try:
        if data.startswith((b"MZ", b"\x7fELF", b"#!", b"PK\x03\x04")):
            raise ValueError()
        if ext == ".pdf":
            if not data.startswith(b"%PDF-") or any(
                k in data
                for k in (b"/JavaScript", b"/Launch", b"/EmbeddedFile", b"/OpenAction")
            ):
                raise ValueError()
            pdf = PdfReader(BytesIO(data), strict=True)
            if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 30:
                raise ValueError()
            for page in pdf.pages:
                if (
                    not 0 < float(page.mediabox.width) <= 4000
                    or not 0 < float(page.mediabox.height) <= 4000
                ):
                    raise ValueError()
        elif ext in (".txt", ".md"):
            if "\x00" in data.decode("utf-8") or data.startswith(b"%PDF"):
                raise ValueError()
        else:
            with Image.open(BytesIO(data)) as image:
                if (
                    image.format not in ("PNG", "JPEG")
                    or image.width * image.height > 16_000_000
                    or max(image.size) > 10000
                    or getattr(image, "n_frames", 1) > 1
                ):
                    raise ValueError()
                image.verify()
    except Exception as exc:
        raise HTTPException(
            415, "Unsupported, encrypted, corrupt or oversized document"
        ) from exc
