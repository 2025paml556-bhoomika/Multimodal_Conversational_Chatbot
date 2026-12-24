"""Speak one English reply with Kokoro-82M, outside the notebook.

Usage:
    python scripts/test_tts_en.py
    python scripts/test_tts_en.py --voices af_heart am_michael --text "Q3 revenue is 90."

Output: outputs/tts_en_kokoro_<voice>_<raw|normalized>.wav
Notebook output: outputs/slice3_en_reply.wav (Stage 6 of ChartTalk.ipynb)
"""

import argparse
import re
import sys
import time
import wave
from pathlib import Path

import numpy as np
import torch
from kokoro import KPipeline
from num2words import num2words

DEFAULT_TEXT = "Q2 revenue 150 is 30 higher than Q1 revenue 120 in this chart."
DEFAULT_VOICES = ["af_heart", "am_michael"]
SAMPLE_RATE_HZ = 24000
OUTPUTS = Path(__file__).resolve().parents[1] / "outputs"

NUMBER_PATTERN = re.compile(r"\d+(?:\.\d+)?")
TERMS = {"INR": "rupees", "KPI": "K P I", "PDF": "P D F", "CSV": "C S V"}


def normalize(text: str) -> str:
    """Spell quarters, terms and numbers so the phonemizer does not guess."""
    text = re.sub(r"\bQ([1-4])\b", lambda match: f"Q {num2words(int(match.group(1)))}", text)
    for term, spoken in TERMS.items():
        text = re.sub(rf"\b{term}\b", spoken, text)
    text = text.replace("%", " percent")
    return NUMBER_PATTERN.sub(lambda match: num2words(float(match.group(0)) if "." in match.group(0) else int(match.group(0))), text)


def synthesize(pipeline: KPipeline, text: str, voice: str) -> tuple[torch.Tensor, str]:
    """Return the waveform and the phonemes that Kokoro used."""
    chunks, phonemes = [], []
    for result in pipeline(text, voice=voice, speed=1.0):
        if result.audio is not None:
            chunks.append(result.audio.cpu())
            phonemes.append(result.phonemes)
    if not chunks:
        raise RuntimeError(f"Kokoro returned no audio for: {text!r}")
    return torch.cat(chunks), " | ".join(phonemes)


def write_wav(path: Path, waveform: torch.Tensor) -> None:
    """Write mono 16-bit PCM, the same format as the notebook writes."""
    pcm = (np.clip(waveform.numpy(), -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(SAMPLE_RATE_HZ)
        handle.writeframes(pcm.tobytes())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--text", default=DEFAULT_TEXT)
    parser.add_argument("--voices", nargs="+", default=DEFAULT_VOICES)
    args = parser.parse_args()
    # The phonemes are IPA. The Windows console code page cannot print them.
    sys.stdout.reconfigure(encoding="utf-8")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    OUTPUTS.mkdir(exist_ok=True)

    started = time.perf_counter()
    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M", device=device)
    print(f"model: hexgrad/Kokoro-82M on {device}, load_s={time.perf_counter() - started:.2f}")

    variants = {"raw": args.text, "normalized": normalize(args.text)}
    for label, text in variants.items():
        print(f"\n[{label}] text: {text}")
        for voice in args.voices:
            started = time.perf_counter()
            waveform, phonemes = synthesize(pipeline, text, voice)
            elapsed = time.perf_counter() - started
            path = OUTPUTS / f"tts_en_kokoro_{voice}_{label}.wav"
            write_wav(path, waveform)
            print(
                f"  voice={voice} audio_s={waveform.shape[0] / SAMPLE_RATE_HZ:.2f} "
                f"peak={waveform.abs().max().item():.3f} time_s={elapsed:.2f}"
            )
            print(f"  phonemes: {phonemes}")
            print(f"  saved: {path}")

    notebook_wav = OUTPUTS / "slice3_en_reply.wav"
    print(f"\nnotebook output: {notebook_wav if notebook_wav.is_file() else 'not found. Run the notebook Stage 6 cell.'}")


if __name__ == "__main__":
    main()
