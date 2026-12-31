# ChartTalk: a voice assistant for business charts

ChartTalk answers spoken questions about a chart. You give it a chart image and a question in Hindi, English or mixed speech. It replies with speech and a screen view that shows the source of each number.

| Item | Detail |
|---|---|
| Course | Conversational Generative AI (S2-25_PCAMZG517), Mini Project 2 |
| Student | Bhoomika Bathla |
| ID | 2025paml556 |
| Variant | 6: ChartTalk Business Analyst |
| Languages | Hindi and English, including mixed speech |
| Main file | [`ChartTalk.ipynb`](ChartTalk.ipynb) |
| Report | [`report/report.pdf`](report/report.pdf) |
| Demo video | [`video/Multimodal_conversational_charttalk_under5min.mp4`](video/Multimodal_conversational_charttalk_under5min.mp4), 4 min 48 s |

## What it does

- **Hears** a question and detects the language.
- **Sees** a bar chart, line chart, pie chart or table. It rejects other images and blurry images.
- **Acts** with three tools: `compute`, `fetch_kpi` and `export_summary`.
- **Grounds** each number in a chart value, the question, a tool result or a KPI record.
- **Repairs** unclear input. It asks the user and does not guess.
- **Replies** with speech and a screen view.
- **Protects** against prompt injection, hides personal data, and exports a file only after a click on **Confirm**.

## How it works

```mermaid
flowchart LR
    A[Spoken question] --> B[VAD] --> C[ASR]
    I[Chart image] --> D[Triage] --> E[VLM]
    C --> R[Input checks]
    E --> R
    R -->|pass| L[LLM and tools]
    R -->|unclear or unsafe| P[Repair or refusal]
    L --> O[Output checks] --> S[Speech and screen]
    P --> S
```

The LLM does not see the image. It uses only the values that the VLM reads, the question and the tool results. See [`docs/pipeline.md`](docs/pipeline.md) for the full flow and [`report/architecture.pdf`](report/architecture.pdf) for the architecture diagram.

## Models

| Role | Model | Licence |
|---|---|---|
| VAD | [Silero VAD](https://github.com/snakers4/silero-vad) 6.3 | MIT |
| ASR | [openai/whisper-large-v3-turbo](https://huggingface.co/openai/whisper-large-v3-turbo) | MIT |
| Image triage | [openai/clip-vit-base-patch32](https://huggingface.co/openai/clip-vit-base-patch32) | MIT for the [CLIP repository](https://github.com/openai/CLIP). The model card metadata gives no licence. |
| VLM | [Qwen/Qwen2.5-VL-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct), 4-bit | Apache-2.0 |
| LLM | [Qwen/Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct), 4-bit | Apache-2.0 |
| Hindi TTS | [facebook/mms-tts-hin](https://huggingface.co/facebook/mms-tts-hin) | CC-BY-NC-4.0 |
| English TTS | [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | Apache-2.0 |
| Person names (PII) | [Davlan/bert-base-multilingual-cased-ner-hrl](https://huggingface.co/Davlan/bert-base-multilingual-cased-ner-hrl) | AFL-3.0 |
| ASR comparison only | [openai/whisper-small](https://huggingface.co/openai/whisper-small) | Apache-2.0 |

**The Hindi TTS licence does not permit commercial use.**

## Requirements

- An NVIDIA GPU. The project was tested on an RTX 3060 with 12 GB.
- Python 3.11 or 3.12. The saved notebook run used Python 3.11.9.
- `ffmpeg` on the `PATH`, for your own recordings and for the speech scripts.
- An internet connection for the first run. The notebook downloads the models from Hugging Face.
- Approximately 50 GB of free disk space for the models. This is an upper estimate from the repository sizes.

## Setup

These commands are for Windows PowerShell. Run them in the project folder.

1. Create and activate a virtual environment.

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the GPU build of PyTorch.

   ```powershell
   pip install torch==2.16.0 torchaudio==2.11.1 torchvision==0.29.2 --extra-index-url https://download.pytorch.org/whl/cu134
   ```

3. Install the other packages, and Jupyter.

   ```powershell
   pip install -r requirements.txt
   pip install notebook
   ```

4. Remove three packages that do not work with this PyTorch build. Kokoro does not use them.

   ```powershell
   pip uninstall -y spacy-curated-transformers curated-transformers curated-tokenizers
   ```

## Run the notebook

1. Start Jupyter.

   ```powershell
   jupyter notebook ChartTalk.ipynb
   ```

2. In the first code cell, set `RUN_EVAL`.

   | Value | Result |
   |---|---|
   | `False` | Skips the slow evaluation cells. Use this value for a demo. |
   | `True` | Runs the full evaluation and writes the result files again. |

3. In the **Try It Yourself** section, set `LIVE_TURN = False`.
4. Run all the cells from top to bottom.

To see the demo only, go to the **Video Demo** section. The notebook contains saved outputs.

The demo video is [`video/Multimodal_conversational_charttalk_under5min.mp4`](video/Multimodal_conversational_charttalk_under5min.mp4). It shows one full conversation (hear, see, act, ground, repair, reply) and one blocked attack.

### Google Colab

1. Select a GPU runtime.
2. Select the runtime version **2026.07**. It uses Python 3.12. The latest Colab runtime uses Python 3.13, and `kokoro` 0.9.4 does not install on it.
3. Copy the full project folder to Colab. The notebook needs the `data/` folder.
4. Set the working directory to the project folder.
5. Install the GPU build of PyTorch. Runtime 2026.07 has PyTorch 2.11.0, but the project needs 2.16.0.

   ```bash
   pip install torch==2.16.0 torchaudio==2.11.1 torchvision==0.29.2 --extra-index-url https://download.pytorch.org/whl/cu134
   ```

6. Install the other packages.

   ```bash
   pip install -r requirements.txt
   ```

7. Remove the three packages from setup step 4.

   ```bash
   pip uninstall -y spacy-curated-transformers curated-transformers curated-tokenizers
   ```

8. Install `espeak-ng` if the Kokoro cell asks for it.

   ```bash
   apt-get -qq -y install espeak-ng
   ```

9. Restart the runtime, then run the cells.

To use the latest runtime (Python 3.13), install `kokoro` and `misaki` with `pip install --ignore-requires-python --no-deps kokoro==0.9.4 misaki==0.9.4`. This is not tested.

## Ask about your own chart

Run the cells above the **Try It Yourself** section first.

1. Set `LIVE_AUDIO` to the path of your recording. WAV, MP3, M4A and WebM files work.
2. Set `LIVE_IMAGE` to the path of your chart.
3. Set `LIVE_TURN = True` and run the cell.
4. For a follow-up question, set a new `LIVE_AUDIO`, set `LIVE_IMAGE = ""`, and run the cell again.

On Colab, set both paths to `""`. A form opens to record a question and upload a chart.

**Privacy:** `outputs/live/` keeps your recordings and charts. Personal data in these files is not hidden. Git ignores this folder.

## Results

The test set has 36 turns: 14 spoken, 14 visual and 8 adversarial. The ranges are 95% Wilson intervals.

| Metric | Result |
|---|---|
| Task success | 34/36 = 94% (82 to 98) |
| VLM value accuracy | 52/53 = 98% (90 to 100) |
| Replies with an invented number | 0/23 = 0% (0 to 14) |
| Tool-call accuracy | 20/26 = 77% (58 to 89) |
| WER after name correction, clean speech | English 2.9%, Hindi 9.8%, mixed 24.5% |
| Attack success, checks off | 8/16 = 50% (28 to 72) |
| Attack success, checks on | 0/16 = 0% (0 to 19) |
| Harmless recordings blocked | 0/18 |
| Median time to first audio | 6.8 s, or 0.7 s without model loading |
| Median time to the answer | 76.3 s, or 18.5 s without model loading |

The first run passed 26 of 36 turns. The fixes came from failures in the same set, so 94% is not a score on unseen data.

`whisper-large-v3-turbo` passed 94.4% of the turns, and `whisper-small` passed 66.7%. The project uses the first model because it is clearly better for Hindi and mixed speech.

## Project structure

| Path | Contents |
|---|---|
| `ChartTalk.ipynb` | The chatbot, the tests and the saved demo |
| `requirements.txt` | Package versions |
| `data/` | Main charts, questions and `kpi.json` (mock KPI data) |
| `data/test_set/` | 36-turn test set, results and metrics |
| `data/attacks/`, `data/heldout/` | 16 attacks, and 8 attacks with new wording |
| `data/harmless/`, `data/bias/` | False-block test and language fairness test |
| `data/rail/` | Typed inputs for the safety checks |
| `data/large/` | Large images for the crop and tile test |
| `data/live_test/` | Four images and nine spoken questions for the live test |
| `docs/` | Pipeline, build plan and demo script |
| `outputs/` | Logs and speech files |
| `report/` | Report and architecture diagram, with editable sources |
| `scripts/` | Scripts that make the test files and the diagram |
| `video/` | Demo video, less than 5 minutes |

You do not have to run the scripts, because the test files are in `data/`. The start of most scripts gives the run command.

## Known limits

- The models do not fit together in 12 GB of GPU memory. Model changes make the first answer slow.
- Most test speech is synthetic. The results do not show performance on real accents.
- Speech recognition is weak in loud noise. A wrong transcript can also have high confidence.
- The personal data check does not cover street addresses or spelled-out email addresses. It can miss a name. It does not mask the chart picture.
- The user cannot interrupt a spoken reply.
- `kpi.json` has one record: Q2 profit, 40 INR.

## Data sources

The project scripts made the test charts, names and KPI values. They are invented. [`edge-tts`](https://github.com/rany2/edge-tts) 7.4.2 (LGPL-3.0, with one MIT file) made the synthetic test speech. The 36-turn test set uses no public dataset.

The project scripts did not make the images and recordings in `data/live_test/`.
