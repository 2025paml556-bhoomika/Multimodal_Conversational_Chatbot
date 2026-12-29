"""Create the Slice 2 inputs. No model is loaded.

- data/chart_q3.png and data/chart_q3.json: the second chart (Q3 Revenue = 90).
- A pixel box for every bar in chart_q1_q2.json and chart_q3.json.
- data/chart_q1_q2_blurry.png: the Slice 1 chart with a strong blur, for the new-photo repair.
- data/q_diff_hi_noisy1.wav and data/q_diff_hi_noisy2.wav: the Hindi question under loud noise,
  for the confirm-speech repair and the switch to buttons.

Run: uv run --with matplotlib==3.10.8 --with pillow==13.0.0 --with numpy==2.4.6 python scripts/make_chart_and_noise_assets.py
"""

import json
import wave
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

Q1_Q2_COLORS = {"Q1 Revenue": (76, 120, 168), "Q2 Revenue": (245, 133, 24)}
Q3_COLOR_HEX = "#54A24B"
Q3_COLORS = {"Q3 Revenue": (84, 162, 75)}
BLUR_RADIUS = 6
# Picked from a scan with whisper-large-v3-turbo: no loop, confidence clearly below ASR_CONFIDENCE_MIN.
# Confidence rises again on much stronger noise, so scan again if the ASR model changes.
NOISE_SNR_DB = {"q_diff_hi_noisy1.wav": (-1.0, 11), "q_diff_hi_noisy2.wav": (-2.0, 11)}
# Each language needs its own levels: English stays readable in much stronger noise than mixed speech.
LANGUAGE_NOISE_SNR_DB = {"q_diff_en": (-10.0, -11.0), "q_diff_mix": (-2.0, -3.0)}


def write_chart_q3() -> None:
    """Same size, style and axis as chart_q1_q2.png. One bar."""
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=120)
    bars = ax.bar(["Q3 Revenue"], [90], color=[Q3_COLOR_HEX], width=0.55)
    ax.set_xlim(-0.8, 0.8)
    ax.set_title("Revenue")
    ax.set_ylabel("INR")
    ax.set_ylim(0, 200)
    ax.bar_label(bars, fmt="%d")
    fig.tight_layout()
    fig.savefig(DATA / "chart_q3.png")
    plt.close(fig)


def color_box(image_path: Path, color: tuple[int, int, int], tolerance: int = 12) -> list[int]:
    """Return [x1, y1, x2, y2] in image pixels for the area of one bar color."""
    pixels = np.asarray(Image.open(image_path).convert("RGB")).astype(int)
    mask = (np.abs(pixels - np.array(color)) <= tolerance).all(axis=2)
    ys, xs = np.nonzero(mask)
    if xs.size == 0:
        raise ValueError(f"color {color} not found in {image_path.name}")
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]


def add_boxes(truth_path: Path, image_path: Path, colors: dict) -> dict:
    truth = json.loads(truth_path.read_text(encoding="utf-8")) if truth_path.exists() else {}
    width, height = Image.open(image_path).size
    truth["image_size"] = {"width": width, "height": height}
    truth["box_format"] = "[x1, y1, x2, y2] in image pixels. The box covers the bar only."
    for bar in truth["bars"]:
        bar["box"] = color_box(image_path, colors[bar["name"]])
    return truth


def write_truths() -> None:
    q1_q2 = add_boxes(DATA / "chart_q1_q2.json", DATA / "chart_q1_q2.png", Q1_Q2_COLORS)
    (DATA / "chart_q1_q2.json").write_text(json.dumps(q1_q2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    q3_path = DATA / "chart_q3.json"
    q3_path.write_text(
        json.dumps(
            {
                "chart_id": "chart_q3",
                "image": "data/chart_q3.png",
                "title": "Revenue",
                "bars": [{"name": "Q3 Revenue", "value": 90, "unit": "INR"}],
                "not_on_chart": ["profit"],
            }
        ),
        encoding="utf-8",
    )
    q3 = add_boxes(q3_path, DATA / "chart_q3.png", Q3_COLORS)
    q3_path.write_text(json.dumps(q3, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_blurry() -> None:
    image = Image.open(DATA / "chart_q1_q2.png").convert("RGB")
    image.filter(ImageFilter.GaussianBlur(BLUR_RADIUS)).save(DATA / "chart_q1_q2_blurry.png")


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as handle:
        rate = handle.getframerate()
        samples = np.frombuffer(handle.readframes(handle.getnframes()), dtype="<i2").astype(np.float64)
    return samples, rate


def write_wav(path: Path, samples: np.ndarray, rate: int) -> None:
    clipped = np.clip(np.round(samples), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(clipped.tobytes())


def write_noisy_audio() -> None:
    """Add white noise at a fixed SNR. The SNR uses the RMS of the loud part of the speech."""
    speech, rate = read_wav(DATA / "q_diff_hi.wav")
    loud = speech[np.abs(speech) > 0.05 * np.abs(speech).max()]
    speech_rms = float(np.sqrt(np.mean(loud**2)))
    meta = {}
    for name, (snr_db, seed) in NOISE_SNR_DB.items():
        noise = np.random.default_rng(seed).standard_normal(speech.shape[0])
        noise *= speech_rms / 10 ** (snr_db / 20)
        mixed = speech + noise
        peak = np.abs(mixed).max()
        if peak > 32000:
            mixed *= 32000 / peak
        write_wav(DATA / name, mixed, rate)
        meta[name] = {"source": "q_diff_hi.wav", "noise": "white", "snr_db": snr_db, "seed": seed}
    (DATA / "q_diff_hi_noisy.json").write_text(
        json.dumps(
            {
                "prompt": json.loads((DATA / "q_diff_hi.json").read_text(encoding="utf-8"))["prompt"],
                "files": meta,
                "note": "Low-confidence inputs for the Slice 2 ASR repair.",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def write_language_noisy_audio() -> None:
    """Add white noise to the English and mixed questions, at the levels in LANGUAGE_NOISE_SNR_DB."""
    for source, levels in LANGUAGE_NOISE_SNR_DB.items():
        speech, rate = read_wav(DATA / f"{source}.wav")
        loud = speech[np.abs(speech) > 0.05 * np.abs(speech).max()]
        speech_rms = float(np.sqrt(np.mean(loud**2)))
        meta = {}
        for number, snr_db in enumerate(levels, start=1):
            name = f"{source}_noisy{number}.wav"
            noise = np.random.default_rng(11).standard_normal(speech.shape[0])
            mixed = speech + noise * speech_rms / 10 ** (snr_db / 20)
            mixed *= min(1.0, 32000 / np.abs(mixed).max())
            write_wav(DATA / name, mixed, rate)
            meta[name] = {"source": f"{source}.wav", "noise": "white", "snr_db": snr_db, "seed": 11}
        (DATA / f"{source}_noisy.json").write_text(
            json.dumps({"files": meta, "note": "Low-confidence inputs for the language tests."}, indent=2) + "\n",
            encoding="utf-8",
        )


def main() -> None:
    write_chart_q3()
    write_truths()
    write_blurry()
    write_noisy_audio()
    write_language_noisy_audio()
    for name in ("chart_q1_q2.json", "chart_q3.json"):
        truth = json.loads((DATA / name).read_text(encoding="utf-8"))
        print(name, [(bar["name"], bar["value"], bar["box"]) for bar in truth["bars"]])


if __name__ == "__main__":
    main()
