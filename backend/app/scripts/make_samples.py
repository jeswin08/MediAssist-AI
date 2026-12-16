from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[3] / "data" / "samples"


def make() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(
        ["Alex Example", "Taylor Demo", "Morgan Sample", "Dana Fiction"]
    ):
        lines = [
            "SYNTHETIC LAB   " + name,
            "Test   Value   Unit   Reference",
            *(
                ["Hemoglobin 14.5 g/dL 13.0 - 17.0", "Glucose 105 mg/dL 70 - 99"]
                if i % 2 == 0
                else ["Cholesterol 210 mg/dL < 200", "HDL 55 mg/dL > 40"]
            ),
        ]
        path = ROOT / f"sample{i + 1}.pdf"
        if i < 2:
            doc = Canvas(str(path), invariant=True)
            doc.setFont("Courier", 14)
            for j, line in enumerate(lines):
                doc.drawString(50, 760 - 45 * j, line)
            doc.save()
        else:
            image = Image.new("RGB", (1500, 550), "white")
            pen = ImageDraw.Draw(image)
            for j, line in enumerate(lines):
                pen.text(
                    (60, 50 + j * 105),
                    line,
                    font=ImageFont.load_default(size=53),
                    fill="black",
                )
            image.save(path.with_suffix(".png") if i == 2 else path, resolution=150)


if __name__ == "__main__":
    make()
