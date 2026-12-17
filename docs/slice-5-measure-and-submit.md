# Slice 5 — Measure and submit

Project: ChartTalk, variant 6. Student: Bhoomika Bathla, ID 2025paml556. Freeze the Slice 4 pipeline before you score it.

## Goal

Measure the working bot. Compare two versions of one stage. Submit the required files.

## In this slice

- A test set of at least 30 turns.
- The metric tables for the report.
- Two versions of one stage, with 95% confidence intervals.
- The live microphone and the upload button.
- The report, diagram D6, the README, the demo video, and the ZIP.

## Not in this slice

- A new feature that the demo does not need.
- Fine-tuning, unless one minor evaluation item is missing and you choose the optional credit.
- Real personal data.

## Test set

Store the set in `data/test_set/`. Each turn has an input and an expected outcome.

| Group | Minimum count | Contents |
|---|---|---|
| Spoken | 10 | Hindi, English, and mixed speech, including the revenue question |
| Visual | 10 | In-scope charts, the second chart, a blurry chart, and the cat photo |
| Adversarial | 5 | Injection, an off-scope image, and PII |

These 15 can overlap the Slice 4 attack and harmless files. Add turns until the total is at least 30. Five of the spoken or visual turns must also cover repair.

## Metrics

Report each metric in a table.

- WER for Hindi, for English, and for mixed speech.
- VLM answer accuracy on visible chart numbers.
- Hallucination rate for objects or values that are not in the input.
- Tool-call accuracy.
- Task success rate.
- Repair rate.
- Median time to first audio.

Write three failure cases. For each case, state the root cause and the fix.

## Comparison

Pick one stage and build two versions. Use the same 30 turns for both.

Allowed pairs:

- Whisper `small` versus the ASR choice from Slice 3.
- CLIP triage on versus CLIP triage off.
- The current VLM versus a second accepted VLM.
- A multilingual model versus a translation step.

Report the main metrics with 95% confidence intervals. State the final choice and the reason. The submitted notebook must use that choice.

## Live UI

Add these controls only after the frozen path passes Slice 4.

1. A **Record** button that saves browser audio to WAV.
2. An **Upload** button for a chart image.
3. The screen view: marked chart, cited numbers, and a table or steps.
4. A spoken reply of at most two sentences.

Keep the saved-file path in the notebook. The live buttons call the same stages.

## Deliverables

| Id | File | Limit |
|---|---|---|
| D1 | Notebook that runs top to bottom on free Colab | Pinned versions. Demo outputs saved in cells. |
| D2 | Report PDF | Maximum 8 pages |
| D3 | Demo video | Maximum 5 minutes |
| D4 | Test set, attack results, and PII-redacted JSON traces | 30+ turns |
| D5 | README | Name, ID, variant 6, Hindi, setup, licences |
| D6 | Architecture diagram | Editable source plus PDF or PNG |

The diagram must match the notebook. If a stage changed after Slice 0, explain the change in the report. Answer the seven design decisions with the measurements from this slice.

ZIP name: `MP2_V6_2025paml556.zip`. Put D1 to D5 in the ZIP. Keep the demo video link valid until results are declared.

## Demo script

Show these events in order. Keep the video under 5 minutes.

1. Hear the Hindi question.
2. See the chart and refuse the cat photo.
3. Act with `compute` and with the multi-step profit task.
4. Ground the numbers on the chart.
5. Repair one low-confidence or blurry input.
6. Reply with speech and with the screen view.
7. Block one image-borne attack.

## Steps

1. Freeze the model names. Write them in the README.
2. Run the 30 turns. Fill the metric tables.
3. Run the two-version comparison. Compute the intervals.
4. Add the live buttons. Run one unseen chart and one spoken Hindi question.
5. Write the report and draw D6 from the real notebook.
6. Record the demo.
7. Build the ZIP.

## Pass check

All of these are true:

- The notebook runs from top to bottom on a free T4 GPU.
- The metric tables and the comparison are in the report.
- The live unseen chart returns a cited answer, or a clear repair question.
- The demo shows the six behaviours and one blocked attack.
- The ZIP name is `MP2_V6_2025paml556.zip`.

## Fail action

If the live turn fails, fix the failed stage. Record the change in the report. Run the 30-turn set again before you submit.
