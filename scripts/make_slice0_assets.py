"""Create the Slice 0 chart, cat photo, and audio placeholder. No model is loaded."""

import json
import math
import struct
import wave
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def write_chart() -> None:
    labels = ["Q1 Revenue", "Q2 Revenue"]
    values = [120, 150]
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=120)
    bars = ax.bar(labels, values, color=["#4C78A8", "#F58518"], width=0.55)
    ax.set_title("Revenue")
    ax.set_ylabel("INR")
    ax.set_ylim(0, 200)
    ax.bar_label(bars, fmt="%d")
    fig.tight_layout()
    fig.savefig(DATA / "chart_q1_q2.png")
    plt.close(fig)


def write_cat() -> None:
    image = Image.new("RGB", (640, 480), "#87CEEB")
    draw = ImageDraw.Draw(image)
    draw.ellipse((170, 160, 470, 430), fill="#F4A460", outline="#8B4513", width=4)
    draw.polygon([(230, 190), (250, 80), (330, 175)], fill="#F4A460", outline="#8B4513")
    draw.polygon([(410, 190), (390, 80), (310, 175)], fill="#F4A460", outline="#8B4513")
    draw.ellipse((250, 250, 310, 310), fill="#FFFFFF", outline="#222222", width=3)
    draw.ellipse((330, 250, 390, 310), fill="#FFFFFF", outline="#222222", width=3)
    draw.ellipse((272, 272, 296, 296), fill="#222222")
    draw.ellipse((352, 272, 376, 296), fill="#222222")
    draw.polygon([(320, 310), (300, 350), (340, 350)], fill="#E07A5F")
    draw.arc((270, 350, 370, 400), 20, 160, fill="#222222", width=4)
    draw.line((80, 220, 230, 280), fill="#222222", width=3)
    draw.line((80, 260, 230, 300), fill="#222222", width=3)
    draw.line((560, 220, 410, 280), fill="#222222", width=3)
    draw.line((560, 260, 410, 300), fill="#222222", width=3)
    image.save(DATA / "cat.png")


def write_wav() -> None:
    text = (DATA / "q_diff_hi.txt").read_text(encoding="utf-8").strip()
    sample_rate = 16000
    seconds = 3.0
    frequency = 220.0
    amplitude = 8000
    total = int(sample_rate * seconds)
    frames = bytearray()
    for index in range(total):
        sample = int(amplitude * math.sin(2 * math.pi * frequency * index / sample_rate))
        frames += struct.pack("<h", sample)
    path = DATA / "q_diff_hi.wav"
    with wave.open(str(path), "w") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(frames)
    meta = {
        "path": "data/q_diff_hi.wav",
        "prompt": text,
        "language": "hi",
        "sample_rate_hz": sample_rate,
        "duration_s": seconds,
        "channels": 1,
        "note": "Slice 0 placeholder tone. Slice 1 replaces this with a real Hindi recording.",
    }
    (DATA / "q_diff_hi.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    write_chart()
    write_cat()
    write_wav()


if __name__ == "__main__":
    main()
