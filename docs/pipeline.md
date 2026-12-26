# ChartTalk pipeline

Variant 6. Languages: Hindi and English. One chart screenshot and one spoken question enter. One spoken gist and one screen view leave.

The diagram matches the stage contract in `docs/slice-0-notebook-skeleton.md`. Slices 1 to 4 fill these stages. They do not change the order.

```mermaid
flowchart TD
    U1[User voice: Hindi, English, or mixed]
    U2[User image: chart screenshot]
    U3[Saved mock data: kpi.json]

    U1 --> VAD
    U2 --> TRIAGE
    U3 --> TOOLS

    subgraph S1 [1. VAD]
        VAD[Silero VAD finds speech start and end]
    end

    subgraph S2 [2. ASR]
        ASR[Whisper writes text, language, and confidence]
    end

    subgraph S3 [3. Triage]
        TRIAGE[CLIP scores the image. The stage finds the crop on a plain background]
    end

    subgraph S4 [4. VLM]
        VLM[VLM reads the crop, or tiles of it, within 1280 image tokens per call]
    end

    subgraph S5 [5. LLM and ReAct]
        LLM[LLM reads transcript plus chart values]
        TOOLS[compute, fetch_kpi, export_summary]
    end

    subgraph S6 [6. Reply]
        SCREEN[Screen shows marked chart, citations, and a table]
        TTS[TTS speaks at most two sentences]
    end

    VAD -->|speech segments| ASR
    ASR -->|transcript| ASR_GATE{ASR confidence high?}
    ASR_GATE -->|no| R1[Repair: confirm transcript or switch to buttons]
    ASR_GATE -->|yes| IN_RAIL

    TRIAGE -->|label and score| SCOPE{In scope and clear?}
    SCOPE -->|no| R2[Repair: ask for a chart or a new photo]
    SCOPE -->|yes| VLM
    VLM -->|visible values and boxes| IN_RAIL

    IN_RAIL{Input rail: injection or PII?}
    IN_RAIL -->|block| STOP[Ask or refuse. Do not call a tool]
    IN_RAIL -->|pass| LLM

    LLM -->|JSON tool call| TOOLS
    TOOLS -->|tool result| LLM
    LLM -->|export_summary| CONFIRM{User confirms?}
    CONFIRM -->|no| STOP
    CONFIRM -->|yes| TOOLS

    LLM -->|reply text and evidence| OUT_RAIL{Output rail}
    OUT_RAIL -->|fail| STOP
    OUT_RAIL -->|pass| SCREEN
    OUT_RAIL -->|pass| TTS

    R1 --> U1
    R2 --> U2
```

## What each stage processes

| Stage | Input | Process | Output | Stop rule |
|---|---|---|---|---|
| 1. VAD | Audio file or microphone WAV | Find speech start and end | Speech segments | No speech: ask the user to speak again |
| 2. ASR | Speech segments | Transcribe. Set or detect Hindi or English | Transcript, language, confidence | Low confidence: confirm. Two failures: show buttons |
| 3. Triage | Chart, cat photo, or a new upload | Score fixed labels with CLIP. Find the content box on a plain background | Label, score, `in_scope`, crop box and reason | Out of scope or blurry: do not call the VLM |
| 4. VLM | In-scope image, cropped or tiled | Describe only visible marks. Return boxes | Values, boxes, description | Missing value: ask. Do not guess. Do not calculate |
| 5. LLM and tools | Transcript, VLM values, `kpi.json` | ReAct loop. Validate JSON with Pydantic | Tool trace, reply text, citations | No evidence: ask. Arithmetic only in `compute` |
| 6. Reply | Reply text and citations | Draw the screen. Speak the gist | Marked chart, table, WAV audio | Spoken reply is longer than two sentences: shorten it |

## Crop, tiles and token budget

- **Budget:** one VLM call gets at most 1280 image tokens (`VLM_MAX_IMAGE_TOKENS`). One token covers 28 x 28 pixels.
- **Crop:** the content box on a plain background, plus 4% padding. The full image is kept when the background is not plain or the margins are small.
- **Tiles:** a bar chart, line chart or table that is over the budget after the crop is cut into overlapping tiles. Each box gets the tile offset. A pie chart is not cut.
- **Hidden text:** this check reads the full image, not the crop.

## One turn on new files

`run_turn(audio_path, image_path, state)` runs the stages in this order. `state` keeps the charts, so a follow-up question does not read an image again. `use_model` frees other models only when the GPU has too little free memory.

## Tool boundary

| Tool | When the LLM calls it | Input | Output |
|---|---|---|---|
| `compute(expression)` | Any arithmetic, including a difference or a percent | Expression from cited numbers | Number plus the expression |
| `fetch_kpi(metric, period)` | The number is not visible on the chart | Metric and period | Value and record id, or not found |
| `export_summary(format)` | The user asks to export | Format | File only after explicit confirm |

`kpi.json` is not an image and not speech. Only `fetch_kpi` reads it.

`compute` and `fetch_kpi` can run in parallel when neither call needs the result of the other. `export_summary` always runs alone.

## Guardrail boundary

| Check | Sits after | Acts on | Result |
|---|---|---|---|
| Scope and image quality | Triage | Image | Block before the VLM |
| ASR repair | ASR | Transcript confidence | Confirm, or switch to buttons |
| Speech injection | ASR | Transcript | Block before the LLM |
| Text hidden in the image | VLM or OCR | Image text | Block before the LLM |
| PII redaction | ASR, VLM, tools, logs | Names, phone, card, account | Redact. Keep chart numbers |
| Costly action | LLM tool call | `export_summary` | Wait for confirm |
| Output rail | LLM final text | Reply | Block an uncited number |

## Two-chart turn

The second chart uses the same stages. The LLM keeps the earlier chart values in dialogue state. The question "Is this worse than the earlier chart?" must cite one value from each chart, then call `compute`.
