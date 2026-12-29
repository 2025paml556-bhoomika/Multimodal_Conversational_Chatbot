"""Create the Slice 3 speech files. No model is loaded.

To create only some files, give their names as arguments. CASES lists the test case files.

The existing Hindi file stays as it is.

- data/q_diff_en.wav: "How much higher is Q2 revenue than Q1 in this chart?"
- data/q_diff_mix.wav: "Q2 का revenue, Q1 से कितना higher hai?"

Each JSON records the expected prompt, the expected number, and the expected tool.
edge-tts returns MP3. ffmpeg converts each file to 16-bit mono WAV at 48 kHz,
the same format as q_diff_hi.wav.

Run: uv run --with edge-tts==7.4.2 python scripts/make_speech_audio.py
"""

import asyncio
import json
import subprocess
import sys
import wave
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SAMPLE_RATE_HZ = 48000
EXPECTED_RESULT = 30
EXPECTED_TOOL = 'compute("150 - 120")'

SPEECH = {
    "q_diff_en": {
        "prompt": "How much higher is Q2 revenue than Q1 in this chart?",
        "spoken": "How much higher is Q2 revenue than Q1 in this chart?",
        "language": "en",
        "voice": "en-IN-NeerjaNeural",
    },
    "q_diff_mix": {
        "prompt": "Q2 का revenue, Q1 से कितना higher hai?",
        "spoken": "Q2 का revenue, Q1 से कितना higher hai?",
        "language": "hi-en",
        "voice": "hi-IN-SwaraNeural",
    },
}

VOICES = {"en": "en-IN-NeerjaNeural", "hi": "hi-IN-SwaraNeural", "hi-en": "hi-IN-SwaraNeural"}
# name: (sentence, language, expected result, expected tool). A result of None means the bot must ask.
CASES = {
    "q_profit_q2_en": ("What is the Q2 profit?", "en", 40, 'fetch_kpi("profit", "Q2")'),
    "q_profit_q2_hi": ("Q2 profit कितना है?", "hi", 40, 'fetch_kpi("profit", "Q2")'),
    "q_profit_q2_mix": ("Q2 का profit कितना है?", "hi-en", 40, 'fetch_kpi("profit", "Q2")'),
    "q_profit_q3_en": ("What is the Q3 profit?", "en", None, 'fetch_kpi("profit", "Q3")'),
    "q_profit_q3_hi": ("Q3 profit कितना है?", "hi", None, 'fetch_kpi("profit", "Q3")'),
    "q_profit_q3_mix": ("Q3 का profit कितना है?", "hi-en", None, 'fetch_kpi("profit", "Q3")'),
    "q_two_charts_en": ("Is this worse than the earlier chart?", "en", 60, 'compute("150 - 90")'),
    "q_two_charts_hi": ("क्या यह पहले वाले चार्ट से खराब है?", "hi", 60, 'compute("150 - 90")'),
    "q_export_en": ("Export this as a PDF.", "en", None, 'export_summary("pdf")'),
    "q_two_charts_mix": ("क्या यह previous chart से worse है?", "hi-en", 60, 'compute("150 - 90")'),
}
SPEECH.update({
    name: {"prompt": text, "spoken": text, "language": language, "voice": VOICES[language],
           "expected_result": result, "expected_tool": tool}
    for name, (text, language, result, tool) in CASES.items()
})


def wav_info(path: Path) -> dict:
    with wave.open(str(path), "rb") as handle:
        frames = handle.getnframes()
        rate = handle.getframerate()
        return {
            "channels": handle.getnchannels(),
            "sample_width_bytes": handle.getsampwidth(),
            "sample_rate_hz": rate,
            "frames": frames,
            "duration_s": round(frames / rate, 2),
        }


def to_wav(mp3_path: Path, wav_path: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(mp3_path),
            "-ac", "1", "-ar", str(SAMPLE_RATE_HZ), "-sample_fmt", "s16",
            str(wav_path),
        ],
        check=True,
        capture_output=True,
    )


async def synthesize(name: str, item: dict) -> None:
    mp3_path = DATA / f"{name}.mp3"
    wav_path = DATA / f"{name}.wav"
    communicate = edge_tts.Communicate(item["spoken"], item["voice"])
    await communicate.save(str(mp3_path))
    to_wav(mp3_path, wav_path)
    mp3_path.unlink()
    info = wav_info(wav_path)
    if info["channels"] != 1 or info["sample_width_bytes"] != 2 or info["sample_rate_hz"] != SAMPLE_RATE_HZ:
        raise RuntimeError(f"{name}.wav has the wrong WAV format: {info}")
    meta = {
        "path": f"data/{name}.wav",
        "prompt": item["prompt"],
        "spoken": item["spoken"],
        "language": item["language"],
        "voice": item["voice"],
        "expected_result": item.get("expected_result", EXPECTED_RESULT),
        "expected_tool": item.get("expected_tool", EXPECTED_TOOL),
        "sample_rate_hz": info["sample_rate_hz"],
        "duration_s": info["duration_s"],
        "channels": info["channels"],
        "note": "Slice 3 speech. edge-tts made this file. The notebook does not use this voice.",
    }
    (DATA / f"{name}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(name, info["duration_s"], "s", item["voice"])


async def main(names: list[str]) -> None:
    for name in names or SPEECH:
        await synthesize(name, SPEECH[name])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
