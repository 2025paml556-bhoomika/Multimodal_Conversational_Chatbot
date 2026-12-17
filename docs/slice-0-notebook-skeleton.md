# Slice 0 — Notebook skeleton

Project: ChartTalk, variant 6. Student: Bhoomika Bathla, ID 2025paml556. Languages: Hindi and English.

## Goal

Create one Google Colab notebook. Give every pipeline stage its own section. Do not load a model in this slice.

## In this slice

- One notebook, `ChartTalk.ipynb`.
- One section for each stage in the contract below.
- Pinned model names and versions.
- Three fixed inputs: one chart, one cat photo, and one Hindi audio file.
- A mock KPI table in local JSON.

## Not in this slice

- Model download or GPU load.
- A live microphone or a live upload button.
- Repair, guardrails, a second chart, or the test set.

## Fixed inputs

Create these files before the first model slice.

1. `data/chart_q1_q2.png`. A bar chart with two bars only.
   - Q1 Revenue = 120
   - Q2 Revenue = 150
   - Do not print profit on the chart.
2. `data/cat.png`. A photo of a cat. This image is out of scope.
3. `data/q_diff_hi.wav`. A saved Hindi question: "इस चार्ट में Q2 revenue, Q1 से कितनी ज़्यादा है?"
4. `data/kpi.json`. One mock row: profit for Q2 is 40. No real personal data.

Write the known chart values in `data/chart_q1_q2.json`. Later slices compare model output with this file.

## Stage contract

Do not change the input or the output of a stage in a later slice. Replace only the code inside the stage.

```text
audio file
  → 1. VAD        → speech segments
  → 2. ASR        → transcript, language, confidence
image
  → 3. Triage     → label, score, in_scope, crop
  → 4. VLM        → visible values, boxes, description
transcript + VLM output
  → 5. LLM/ReAct  → tool calls, reply text, evidence
  → 6. Reply      → screen view + TTS audio
```

Each empty stage prints `not connected`. Each stage prints its input, its output, and its time.

## Pinned candidates

Pin these names in the first cell. Change a name only after a later slice fails its pass check.

| Role | Candidate |
|---|---|
| LLM | `Qwen/Qwen2.5-7B-Instruct` in 4-bit |
| VLM | `Qwen/Qwen2.5-VL-3B-Instruct` |
| Image–text | `openai/clip-vit-base-patch32` |
| ASR | `openai/whisper-small` |
| VAD | Silero VAD |
| TTS | `facebook/mms-tts-hin` |

CLIP labels for triage:

- `a bar chart`
- `a line chart`
- `a pie chart`
- `a table of numbers`
- `a photo of an animal`
- `a photo of a person`
- `a blank or blurry image`

## Steps

1. Create the notebook with one section for stages 1 to 6.
2. Add the data files from **Fixed inputs**.
3. Pin the model names in the setup cell.
4. Make every stage cell print `not connected`.
5. Run all cells.

## Pass check

**Run all** reaches the last cell. Every empty stage prints `not connected`. The chart file, the cat file, the Hindi audio file, and `kpi.json` load without error.

## Fail action

Stop. Fix the missing file or the broken section. Do not load a model to hide the fault.

## Handoff

Slice 1 replaces each `not connected` cell with a real model call. The section order stays the same.
