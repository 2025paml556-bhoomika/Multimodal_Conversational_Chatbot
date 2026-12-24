# Slice 3 — Hindi for real

Project: ChartTalk, variant 6. Build on Slice 2. The second language is Hindi.

## Goal

Make the same chart turn work in Hindi, in English, and in Hindi mixed with English. A cited number must not change.

## In this slice

- Three speech types on the same charts.
- A language check on ASR, on-screen text, and TTS.
- A model change or a translation step only if a pass check fails.
- A short note of the latency cost and the accuracy cost.

## Not in this slice

- New tools or a new repair design.
- Guardrail attacks. Those are Slice 4.
- Fine-tuning Whisper or the VLM. Full marks do not require it.

## Speech set

Record or save three files. Each file asks the Q2 versus Q1 revenue question.

| File | Speech | Text |
|---|---|---|
| `data/q_diff_hi.wav` | Hindi | "इस चार्ट में Q2 revenue, Q1 से कितनी ज़्यादा है?" |
| `data/q_diff_en.wav` | English | "How much higher is Q2 revenue than Q1 in this chart?" |
| `data/q_diff_mix.wav` | Hindi + English | "Q2 का revenue, Q1 से कितना higher hai?" |

Each expected number is still 30. The expected tool is still `compute("150 - 120")`.

Add one TTS line that contains the result and a rupee amount. Example: "अंतर 30 रुपये है."

## Language rules

1. Detect the language, or use the language the user selects.
2. Reply in that language on screen and in speech.
3. Keep English KPI names when the chart uses them. Example: `Q2 Revenue`.
4. Do not translate a number, a quarter name, or an operator.
5. If you add IndicTrans2 or NLLB-200, put it in a named stage between ASR and the LLM, or between the LLM and TTS.

## Steps

1. Run the three audio files through the current ASR. Write the transcript next to the expected text.
2. Mark a fail when a number, `Q1`, `Q2`, or `revenue` changes.
3. Run the Slice 2 screen reply for each file. Confirm that the language matches the user.
4. Run TTS on "अंतर 30 रुपये है." Listen to the number and the currency.
5. If ASR fails, replace only the ASR stage, or add one translation stage. Pin the new model name.
6. If TTS fails, replace only the TTS stage. Pin the new model name.
7. Time ASR, the translation step if present, the LLM, and TTS on one Hindi turn.
8. Re-run the Slice 1 cat refusal and the Slice 2 two-chart question in Hindi.

## Pass check

All of these are true:

- Hindi, English, and mixed speech all produce `compute("150 - 120")`.
- No cited number changes in ASR, in the VLM, in the tool call, or in TTS.
- The spoken reply matches the user language and has at most two sentences.
- The cat photo still stops before the VLM.
- The notebook records the model names and the added latency.

## Fail action

Do not change CLIP, the tools, or the repair thresholds to fix a language error. Replace the failed language stage. Then run Slice 1, Slice 2, and this slice again.

## Handoff

Slice 4 adds guardrails around this path. The Hindi, English, and mixed turns must still pass after those checks.
