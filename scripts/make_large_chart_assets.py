"""Create large screenshots with small text, to test the crop and the tiles. No model is loaded.

- data/large/margins_q1_q2.png: a small chart on a 3200 x 2000 plain canvas. The crop must find it.
- data/large/margins_q3.png: the same layout with one bar, for a two-chart conversation.
- data/large/margins_q3_blurry.png: margins_q3.png with a strong blur, for the new-photo repair in the demo.
- data/large/monthly_wide.png: a 3600 x 1400 chart with 12 bars. It stays over the token budget after the crop.
- A truth file with the value and the pixel box of each bar, next to each image.

Run: uv run --with matplotlib==3.10.8 --with pillow==13.0.0 --with numpy==2.4.6 python scripts/make_large_chart_assets.py
"""

import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[1] / "data" / "large"
DPI = 100
BLUR_RADIUS = 8
CANVAS = (3200, 2000)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_VALUES = [312, 287, 345, 398, 361, 429, 473, 456, 418, 502, 547, 589]


def draw_chart(names: list[str], values: list[int], size: tuple[int, int], font: float, y_max: int):
    """Return the chart image and the pixel box of each bar."""
    fig, ax = plt.subplots(figsize=(size[0] / DPI, size[1] / DPI), dpi=DPI)
    bars = ax.bar(names, values, width=0.55, color="#4C78A8")
    if len(names) == 1:
        ax.set_xlim(-0.8, 0.8)
    ax.set_ylim(0, y_max)
    ax.set_title("Revenue", fontsize=font * 1.2)
    ax.set_ylabel("INR", fontsize=font)
    ax.tick_params(labelsize=font)
    ax.bar_label(bars, fmt="%d", fontsize=font)
    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png")
    boxes = []
    for bar in bars:
        extent = bar.get_window_extent()
        boxes.append([round(extent.x0), round(size[1] - extent.y1), round(extent.x1), round(size[1] - extent.y0)])
    plt.close(fig)
    return Image.open(buffer).convert("RGB"), boxes


def save(stem: str, image: Image.Image, names: list[str], values: list[int], boxes: list[list[int]]) -> None:
    image.save(OUT / f"{stem}.png")
    truth = {
        "chart_id": stem,
        "image": f"data/large/{stem}.png",
        "title": "Revenue",
        "image_size": {"width": image.width, "height": image.height},
        "box_format": "[x1, y1, x2, y2] in image pixels. The box covers the bar only.",
        "bars": [
            {"name": name, "value": value, "unit": "INR", "box": box}
            for name, value, box in zip(names, values, boxes)
        ],
    }
    (OUT / f"{stem}.json").write_text(json.dumps(truth, indent=2) + "\n", encoding="utf-8")
    print(stem, image.size, [(bar["name"], bar["value"], bar["box"]) for bar in truth["bars"]])


def on_canvas(stem: str, names: list[str], values: list[int], corner: tuple[int, int]) -> None:
    chart, boxes = draw_chart(names, values, (1100, 620), font=10, y_max=300)
    canvas = Image.new("RGB", CANVAS, "white")
    canvas.paste(chart, corner)
    dx, dy = corner
    save(stem, canvas, names, values, [[x1 + dx, y1 + dy, x2 + dx, y2 + dy] for x1, y1, x2, y2 in boxes])


def write_blurry() -> None:
    image = Image.open(OUT / "margins_q3.png").convert("RGB")
    image.filter(ImageFilter.GaussianBlur(BLUR_RADIUS)).save(OUT / "margins_q3_blurry.png")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    on_canvas("margins_q1_q2", ["Q1 Revenue", "Q2 Revenue"], [210, 265], (1500, 300))
    on_canvas("margins_q3", ["Q3 Revenue"], [180], (400, 1000))
    write_blurry()
    names = [f"{month} 2025" for month in MONTHS]
    chart, boxes = draw_chart(names, MONTH_VALUES, (3600, 1400), font=13, y_max=700)
    save("monthly_wide", chart, names, MONTH_VALUES, boxes)


if __name__ == "__main__":
    main()
