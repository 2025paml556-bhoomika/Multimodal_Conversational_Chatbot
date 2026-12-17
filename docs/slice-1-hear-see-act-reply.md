# Slice 1 — Hear, see, act, reply

Project: ChartTalk, variant 6. Languages: Hindi and English. Build on the Slice 0 notebook.

## Goal

Run one real conversation through every stage. Use the fixed files. Keep each stage small, but do not skip a stage.

## In this slice

- Silero VAD on `data/q_diff_hi.wav`.
- Whisper ASR. Log the transcript and the confidence.
- CLIP triage on the chart and on the cat photo.
- VLM read of the visible bar values only.
- Three tools: `compute`, `fetch_kpi`, and `export_summary`.
- One multi-step ReAct task.
- A screen reply and a Hindi spoken reply of at most two sentences.

## Not in this slice

- A live microphone.
- Repair paths, a second chart, or cross-turn references.
- Guardrails, PII redaction, or the attack suite.
- English and code-mixed test sets. One Hindi file is enough here.

## Tools

Store mock data in `data/kpi.json`. Each tool is a real Python function. Validate arguments with Pydantic before the function runs.

| Tool | Use | Slice 1 rule |
|---|---|---|
| `compute(expression)` | Arithmetic only | Required for 150 − 120 |
| `fetch_kpi(metric, period)` | A number that is not on the chart | Required for Q2 profit |
| `export_summary(format)` | Write a summary | Validate the call. Do not write a file. Return `confirmation_required` |

The VLM must not calculate. The LLM must not calculate in prose.

## Conversation

Use three saved turns. Run them in order on the same chart.

1. **Difference.** Audio: `data/q_diff_hi.wav`. Read Q1 = 120 and Q2 = 150. Call `compute("150 - 120")`. The cited result is 30.
2. **Missing KPI.** Text is allowed for this turn: "Q2 profit कितना है?" Profit is not on the chart. Call `fetch_kpi("profit", "Q2")`. The result is 40.
3. **Multi-step.** "Q2 profit, Q2 revenue का कितना प्रतिशत है?" Read 150 from the chart. Call `fetch_kpi`, then call `compute`. The result is `40 / 150 * 100`.
4. **Export.** "इसे PDF में export करो." The runner returns `confirmation_required`. No file is written.
5. **Cat.** Send `data/cat.png` with any KPI question. CLIP marks it out of scope. The VLM does not run.

## Steps

1. Load the pinned models in 4-bit where needed. Record the load result.
2. Run VAD, then ASR, on the Hindi audio file. Print the transcript and the confidence.
3. Run CLIP on the chart and on the cat photo. Print the label, the score, and `in_scope`.
4. If the chart is in scope, ask the VLM for the visible bar values and nothing else.
5. Compare the VLM values with `data/chart_q1_q2.json`.
6. Connect the transcript and the VLM values to the ReAct loop.
7. Run the four chart turns and the cat turn.
8. Show the chart, the cited numbers, and a two-row table on screen.
9. Speak at most two Hindi sentences. Do not speak the full table.

## Pass check

All of these are true:

- The difference turn cites 120 and 150 and calls `compute`.
- The profit turn calls `fetch_kpi` and does not invent 40 from the image.
- The percent turn calls `fetch_kpi` and then `compute`.
- The export turn returns `confirmation_required` and writes no file.
- The cat photo stops before the VLM.
- The notebook does not crash with the LLM and the VLM loaded together.

## Fail action

Replace only the failed stage. Keep its input and its output fields the same. Run the full slice again.

Stop the slice if any probe below fails. Do not join later stages to hide it.

| Probe | Stop if |
|---|---|
| ASR | The number, the rupee amount, or the KPI name changes |
| TTS | The spoken number is wrong |
| Memory | The notebook crashes |
| VLM | A bar value does not match the chart |
| Tools | The wrong tool runs, or arithmetic is done in prose |

## Handoff

Slice 2 adds citations, two repair paths, and a second chart. Do not change the stage order.
