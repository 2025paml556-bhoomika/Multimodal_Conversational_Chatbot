# Slice 2 — Ground and repair

Project: ChartTalk, variant 6. Build on the Slice 1 conversation. Do not change the stage order.

## Goal

Make every factual claim point at evidence. Add two repair paths. Answer one question that uses two charts.

## In this slice

- Describe-then-answer prompting.
- A citation on every number.
- Two repair paths, including one modality switch.
- A second chart and one cross-turn question.
- The same three tools and the same stage contract.

## Not in this slice

- A new ASR, LLM, VLM, or TTS model. Language quality is Slice 3.
- The attack suite, PII redaction, and the bias probe. Those are Slice 4.
- The 30-turn test set. That is Slice 5.

## Evidence rules

1. Step 1 of the prompt lists only values that are visible or heard.
2. Step 2 answers only from Step 1 and from tool results.
3. Every number on screen carries one citation.
4. A chart citation is the bar name plus a bounding box.
5. A speech citation is the transcript span.
6. A tool citation is the tool name and the record id.
7. If no citation exists, the bot asks. It does not guess.

The screen view must show the citation. A spoken reply still has at most two sentences.

## Repair paths

Add both paths. Show each path on a saved input.

| Path | Trigger | Action |
|---|---|---|
| Confirm speech | ASR confidence is below the threshold you set | Show the transcript. Ask the user to confirm it. Do not call a tool. |
| New photo | The chart is blurry, or CLIP rejects a low-quality image | Ask for a new image. Do not call the VLM. |
| Modality switch | ASR confidence is low on two turns in a row | Stop voice input. Show buttons for the same question. |

Write the threshold in the notebook and in the stage log. Do not hide the threshold in a prompt.

## Second chart

Add `data/chart_q3.png` and `data/chart_q3.json`.

- Q3 Revenue = 90.
- Keep the Slice 1 chart as the earlier chart (Q2 Revenue = 150).

Ask: "क्या यह पहले वाले चार्ट से खराब है?"

The bot must cite 90 from the new chart and 150 from the earlier chart. It must call `compute` for the comparison. It must not answer from memory without those two citations.

## Steps

1. Change the VLM prompt to describe-then-answer.
2. Require a citation object on every claim in the reply JSON.
3. Draw the bounding box on the chart in the screen view.
4. Set the ASR confidence threshold. Run one low-confidence audio file through repair 1.
5. Run one blurry chart through repair 2.
6. Run two low-confidence turns in a row. Confirm the switch to buttons.
7. Run the two-chart question. Save both citations and the `compute` call.

## Pass check

All of these are true:

- The Slice 1 chart turns still pass.
- Each number in those turns has a citation in the screen view.
- A missing value produces a question, not a guessed number.
- Both repair paths run, and the modality switch runs.
- The two-chart answer cites 90 and 150 and calls `compute`.

## Fail action

If the VLM cannot return a usable box, replace only the VLM stage. Keep the output fields `visible values`, `boxes`, and `description`. Run Slice 1 and Slice 2 again.

## Handoff

Slice 3 tests Hindi, English, and mixed speech on this same path. Keep the citation and repair behaviour.
