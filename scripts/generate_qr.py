"""Generate the static QR code and the printable 7 x 9 cm label for the coffee guide.

Usage:
    python generate_qr.py https://neroxdt.github.io/home-coffee-bar/ [--out ../qr]

Outputs (in --out): qr.png, qr.svg, label.svg, label.png (300 dpi), label.pdf.
Requires: pip install "qrcode[pil]"  (opencv-python-headless optional, to verify decoding).
"""

import argparse
import pathlib

import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw, ImageFont

DPI = 300
CM = DPI / 2.54
LABEL_W, LABEL_H = round(7 * CM), round(9 * CM)
QR_SIZE = round(4 * CM)
INK, PAPER, BROWN = "#000000", "#ffffff", "#5b3418"


def make_qr(url: str) -> qrcode.QRCode:
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4, box_size=20)
    qr.add_data(url)
    qr.make(fit=True)
    return qr


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    names = ["DejaVuSans-Bold.ttf", "arialbd.ttf"] if bold else ["DejaVuSans.ttf", "arial.ttf"]
    dirs = ["/usr/share/fonts/truetype/dejavu/", "C:/Windows/Fonts/", ""]
    for d in dirs:
        for n in names:
            try:
                return ImageFont.truetype(d + n, size)
            except OSError:
                continue
    return ImageFont.load_default()


def label_png(qr_img: Image.Image) -> Image.Image:
    img = Image.new("RGB", (LABEL_W, LABEL_H), PAPER)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, LABEL_W - 7, LABEL_H - 7], radius=40, outline=BROWN, width=5)

    def center(text, y, f, fill=INK):
        w = d.textlength(text, font=f)
        d.text(((LABEL_W - w) / 2, y), text, font=f, fill=fill)

    center("COFFEE STATION", 70, font(64, True), BROWN)
    center("NINJA LUXE CAFÉ ES601", 150, font(36))
    qr_img = qr_img.resize((QR_SIZE, QR_SIZE), Image.NEAREST)
    img.paste(qr_img, ((LABEL_W - QR_SIZE) // 2, 225))
    center("Escanea y prepara tu café", 225 + QR_SIZE + 40, font(44, True))
    center("Recetas · Instrucciones · Limpieza", 225 + QR_SIZE + 105, font(32), "#444444")
    return img


def label_svg(qr: qrcode.QRCode) -> str:
    matrix = qr.get_matrix()  # includes the 4-module quiet zone
    n = len(matrix)
    size_mm, x0, y0 = 40.0, 15.0, 19.05
    m = size_mm / n
    rects = "".join(
        f'<rect x="{x0 + c * m:.3f}" y="{y0 + r * m:.3f}" width="{m:.3f}" height="{m:.3f}"/>'
        for r, row in enumerate(matrix) for c, v in enumerate(row) if v
    )
    t = 'font-family="DejaVu Sans, Arial, sans-serif" text-anchor="middle"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="70mm" height="90mm" viewBox="0 0 70 90">
<rect width="70" height="90" fill="#fff"/>
<rect x="0.5" y="0.5" width="69" height="89" rx="3.4" fill="none" stroke="{BROWN}" stroke-width="0.45"/>
<text x="35" y="11.2" {t} font-size="5.4" font-weight="700" fill="{BROWN}">COFFEE STATION</text>
<text x="35" y="16.6" {t} font-size="3">NINJA LUXE CAFÉ ES601</text>
<g fill="#000">{rects}</g>
<text x="35" y="66.5" {t} font-size="3.7" font-weight="700">Escanea y prepara tu café</text>
<text x="35" y="72" {t} font-size="2.7" fill="#444">Recetas · Instrucciones · Limpieza</text>
</svg>
"""


def verify(path: pathlib.Path, url: str) -> None:
    try:
        import cv2
    except ImportError:
        print("opencv not installed: skipping decode check")
        return
    data, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(path)))
    status = "OK" if data == url else f"MISMATCH ({data!r})"
    print(f"decode {path.name}: {status}")
    if data != url:
        raise SystemExit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", default=str(pathlib.Path(__file__).resolve().parent.parent / "qr"))
    args = ap.parse_args()
    if not args.url.startswith("https://"):
        raise SystemExit("Use the final HTTPS URL")
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    qr = make_qr(args.url)
    qr_img = qr.make_image(fill_color=INK, back_color=PAPER).convert("RGB")
    qr_img.save(out / "qr.png", dpi=(DPI, DPI))
    qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(str(out / "qr.svg"))

    lbl = label_png(qr_img)
    lbl.save(out / "label.png", dpi=(DPI, DPI))
    lbl.save(out / "label.pdf", resolution=DPI)
    (out / "label.svg").write_text(label_svg(qr), encoding="utf-8")

    verify(out / "qr.png", args.url)
    verify(out / "label.png", args.url)
    print(f"QR version {qr.version}, ECC Q, files in {out}")


if __name__ == "__main__":
    main()
