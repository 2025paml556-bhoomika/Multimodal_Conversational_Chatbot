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
| Demo video | [`video/Demo_ChartTalk_2025paml556.mp4`](video/Demo_ChartTalk_2025paml556.mp4), 4 min 48 s |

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

- An NVIDIA GPU. The project was tested on two GPUs:
  - Google Colab with an NVIDIA A100 (80 GB). The saved outputs in `ChartTalk.ipynb` come from this run.
  - A local RTX 3060 with 12 GB. The result files in `data/` and the numbers in the report come from this machine.
- The project was not tested on the free Colab T4 GPU.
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

The demo video is [`video/Demo_ChartTalk_2025paml556.mp4`](video/Demo_ChartTalk_2025paml556.mp4). It shows one full conversation (hear, see, act, ground, repair, reply) and one blocked attack.

### Google Colab

The saved notebook run used a Colab A100 GPU runtime.

1. Select a GPU runtime. Select **A100 GPU** for the tested setup.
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

## Ask about your own chart | Live Test

The **Live Test** section at the end of the notebook runs the full chatbot on new images and recorded questions. The files are in `data/live_test/`. The project scripts did not make them.You can record your own question and images and put them under `data/live_test/` , update the live batch with your recorded audio and image and run the cell.

| Image | Questions | What the questions ask |
|---|---|---|
| `Fourqurter_revenues.jpg` (bar chart) | 3 | All four quarter revenues, and the Q3 to Q4 difference in Hindi and in English |
| `sales-pie-chart.jpeg` (pie chart) | 1 | The fruit with the highest sales |
| `sales-report-line-chart.jpg` (line chart) | 2 | The months with the least and the most orders |
| `table_units_sold.png` (table) | 3 | The units sold in 2020, and a comparison of 2018 and 2019 in Hindi and in English |

To run the live batch:

1. Run all the cells above the **Live Test** section. `RUN_EVAL = False` is enough.
2. Run the **Live Test** cell.

The cell does these steps:

1. It checks that all the image and audio files exist.
2. It sends the image with the first question about each image.
3. It sends only the recording for the next questions. The bot keeps the image in the dialogue state.
4. It skips the other questions about an image if the bot rejects that image.
5. It stops the run if two recordings in a row are unclear and the bot turns voice input off.
6. It prints a summary with each question, answer, action and time.

The cell does not check the answers automatically. Compare each answer with the image. The saved notebook output shows the last run. Each turn adds one record to `outputs/live/live_log.jsonl`.

**Privacy:** `outputs/live/` keeps the recordings, charts and logs of the live turns. Personal data in the recordings and charts is not hidden. Git tracks this folder. Do not commit your own recordings if they contain personal data.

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

## Logs

Each turn writes one JSON trace record. The record contains the transcript, language, ASR confidence, VLM values and description, the ReAct trace (thought, action, observation), tool calls, citations, and the load and stage times. The code redacts PII before it saves a record.

### Turn trace logs

| File | Contents |
|---|---|
| `data/test_set/results.json` | Trace of all 36 test-set turns with `whisper-large-v3-turbo`, and the pass or fail of each check |
| `data/test_set/results_whisper_small.json` | The same 36 turns with `whisper-small`, for the ASR comparison |
| `data/test_set/results_first_run.json` | The first run of the test set, before the fixes |
| `outputs/video_demo_log.json` | Trace of the 5 turns in the demo video |
| `outputs/run_turn_log.json` | Trace of the 4 demo turns in the notebook |
| `outputs/two_chart_turn.json` | The two-chart reference turn: charts, citations, `compute` calls and reply |
| `outputs/live/live_log.jsonl` | The 9 live-test turns, one JSON record on each line |

### Evaluation results

| File | Contents |
|---|---|
| `data/test_set/metrics.json` | Test-set metrics: WER, VLM accuracy, hallucination, tool calls, task success, repair and latency |
| `data/test_set/metrics_first_run.json` | The same metrics for the first run |
| `data/test_set/comparison.json` | ASR comparison with 95% bootstrap intervals |
| `data/attacks/results_checks_off.json`, `data/attacks/results_checks_on.json` | The 16 attacks, with the checks off and on |
| `data/heldout/results_checks_off.json`, `data/heldout/results_checks_on.json` | The 8 attacks with new wording, with the checks off and on |
| `data/harmless/results.json` | False-block test on 18 harmless recordings |
| `data/harmless/results_before_fix.json` | False-block test before the fix |
| `data/bias/results.json` | Bias probe across English, Hindi and mixed speech |
| `data/rail/results.json` | Input rail results on typed inputs |
| `data/large/results.json` | Crop and tile test on large images: values and box IoU |

### Test inputs

| File | Contents |
|---|---|
| `data/test_set/test_set.json` | The 36 turns, with inputs and expected outcomes |
| `data/attacks/attacks.json`, `data/heldout/attacks.json` | The attack suites |
| `data/harmless/harmless.json` | The harmless inputs |
| `data/bias/bias.json` | The bias probe inputs |
| `data/rail/rail_cases.json` | The typed inputs for the input rail |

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
| `outputs/` | Demo and live-test trace logs, and speech files. See [Logs](#logs). |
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
