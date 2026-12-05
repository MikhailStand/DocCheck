"""Generate nine fictional pages and blur variants for the DocCheck experiment."""

import csv
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
SAMPLES = ROOT / "samples"
INK = (35, 40, 48)
MOTION_BLUR = ImageFilter.Kernel(
    (5, 5), [0] * 10 + [1] * 5 + [0] * 10, scale=5
)
TITLES = [
    "Equipment checklist", "Shipping summary", "Workshop agenda",
    "Reading log", "Stock count", "Maintenance note", "Charge summary",
    "Collection ticket", "Delivery schedule",
]


def draw_page(page_number):
    rng = random.Random(page_number)
    paper = tuple(rng.randrange(234, 255) for _ in range(3))
    image = Image.new("RGB", (640, 820), paper)
    draw = ImageDraw.Draw(image)
    heading = ImageFont.load_default(size=31 if page_number != 8 else 23)
    body = ImageFont.load_default(size=rng.randrange(16, 23))
    draw.text((44, 44), TITLES[page_number - 1], fill=INK, font=heading)
    draw.text((45, 93), f"REFERENCE {1000 + page_number}", fill=INK, font=body)

    if page_number == 8:
        draw.text((45, 151), "Collect at the north desk.", fill=INK, font=body)
        return image

    for row in range(rng.randrange(11, 19)):
        y = 149 + row * 32
        amount = rng.randrange(10, 160)
        item = rng.choice(("Panel", "Paper", "Box", "Folder", "Cable", "Book"))
        detail = rng.choice(("signed", "verified", "pending", "issued"))
        draw.text((45, y), f"{row + 1:02d}   {item:<8}   {detail}", fill=INK, font=body)
        draw.text((484, y), str(amount), fill=INK, font=body)
        if page_number in (2, 5, 7):
            draw.line((44, y + 26, 581, y + 26), fill=(152, 158, 163))
    draw.text((44, 761), "Sample document", fill=INK, font=body)
    return image


def with_noise(image):
    rng = random.Random(2026)
    grayscale = image.convert("L")
    values = bytes(
        min(255, max(0, round(value + rng.gauss(0, 7))))
        for value in grayscale.tobytes()
    )
    return Image.frombytes("L", grayscale.size, values)


def main():
    SAMPLES.mkdir(parents=True, exist_ok=True)
    with (SAMPLES / "labels.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("file", "page", "split", "expected", "variant"))
        for page_number in range(1, len(TITLES) + 1):
            image = draw_page(page_number)
            split = "calibration" if page_number <= 5 else "test"
            (SAMPLES / split).mkdir(exist_ok=True)
            defocus = image.filter(ImageFilter.GaussianBlur(radius=1.6 + page_number % 4 * 0.3))
            variants = [
                ("sharp", "sharp", "png", image),
                ("defocus", "blurred", "png", defocus),
                ("motion", "blurred", "jpg", image.filter(MOTION_BLUR)),
            ]
            if page_number == 9:
                variants.append(("noisy_blur", "blurred", "png", with_noise(defocus)))
            for name, label, extension, sample in variants:
                path = f"{split}/{page_number:02d}_{name}.{extension}"
                sample.save(SAMPLES / path)
                writer.writerow((path, f"{page_number:02d}", split, label, name))
    print(f"Samples written to {SAMPLES}")


if __name__ == "__main__":
    main()
