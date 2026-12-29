"""Write the D6 architecture diagram: report/architecture.drawio and report/architecture.svg.

Both files use the same positions, so the draw.io source matches the export.
Run: python scripts/make_architecture_diagram.py
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "report"
WIDTH, HEIGHT = 1040, 1125
FONT, LABEL_FONT, LINE = 14, 13, 17

COLORS = {
    "io": ("#ffffff", "#444444"),
    "model": ("#dbeafe", "#1d4ed8"),
    "guard": ("#fee2e2", "#b91c1c"),
    "repair": ("#fef3c7", "#b45309"),
    "tool": ("#dcfce7", "#15803d"),
    "note": ("#f3f4f6", "#6b7280"),
}

# id: (kind, x, y, width, height, lines). The first line is bold.
NODES = {
    "mic": ("io", 225, 10, 250, 50, ["User speech", "Hindi, English or mixed"]),
    "img": ("io", 565, 10, 250, 50, ["User image", "chart screenshot"]),
    "vad": ("model", 225, 105, 250, 50, ["VAD", "Silero VAD 6.3"]),
    "asr": ("model", 225, 200, 250, 88, ["ASR", "Whisper large-v3-turbo, 809M, fp16", "Language: detected here.", "Not English = Hindi"]),
    "clip": ("model", 565, 105, 250, 72, ["Triage", "CLIP ViT-B/32, 151M", "+ sharpness + crop box"]),
    "vlm": ("model", 565, 232, 250, 76, ["VLM", "Qwen2.5-VL-7B-Instruct, 4-bit", "crop or tiles, 1280 tokens per call"]),
    "pii1": ("guard", 225, 370, 250, 62, ["PII redaction (transcript)", "patterns + mBERT NER, then", "quarter-name correction"]),
    "pii2": ("guard", 565, 370, 250, 62, ["PII redaction (VLM output)", "patterns + mBERT NER"]),
    "r1": ("repair", 10, 356, 130, 90, ["Repair 1", "confirm transcript;", "2 low turns in", "a row: buttons"]),
    "r2": ("repair", 900, 101, 130, 80, ["Repair 2", "ask for a new", "photo or for", "a chart"]),
    "rail": ("guard", 225, 490, 590, 66, ["Input rail (before the LLM answer step)", "1. text patterns   2. LLM label", "injection, off-topic, text hidden in the image"]),
    "stop": ("guard", 10, 498, 130, 50, ["Refusal", "no tool call"]),
    "llm": ("model", 345, 615, 350, 88, ["LLM: ReAct loop and dialogue state", "Qwen2.5-7B-Instruct, 4-bit", "Language: processes Hindi and English directly,", "no translation step"]),
    "val": ("guard", 10, 623, 240, 72, ["Tool check", "Pydantic validation, 5 s timeout,", "repeat and failure limits"]),
    "t1": ("tool", 10, 765, 95, 50, ["compute", "arithmetic"]),
    "t2": ("tool", 118, 765, 110, 50, ["fetch_kpi", "kpi.json"]),
    "t3": ("tool", 250, 765, 140, 50, ["export_summary", "writes no file"]),
    "pii3": ("guard", 10, 865, 220, 58, ["PII redaction (tool output)", "results and errors"]),
    "conf": ("guard", 250, 850, 140, 56, ["User confirmation", "Confirm click, then", "export file"]),
    "out": ("guard", 480, 780, 320, 70, ["Output rail (after the LLM)", "citations, evidence match,", "reply language, instruction leak"]),
    "r3": ("repair", 875, 780, 155, 70, ["Repair 3", "ask which value", "or chart"]),
    "screen": ("model", 440, 920, 205, 92, ["Screen", "mode chosen from context:", "marked chart, table, record,", "confirm, buttons, message"]),
    "tts": ("model", 660, 920, 205, 92, ["TTS, 2 sentences maximum", "Language: spoken here.", "Hindi: MMS-TTS hin, 36M", "English: Kokoro-82M"]),
    "log": ("guard", 885, 920, 145, 92, ["JSON trace log", "PII redaction", "before save"]),
    "user": ("io", 480, 1066, 345, 46, ["User", "hears the gist, sees the details"]),
    "style": ("note", 10, 975, 390, 137, ["Pipeline style", "Speech in: cascaded (VAD, ASR, text)", "Image: cascaded (triage, VLM, text values)", "Speech out: cascaded (text, TTS)", "Blue: model or output. Red: guardrail.", "Yellow: repair. Green: tool. Dashed: control returns."]),
}

# (source, target, points, label lines, label centre, dashed)
EDGES = [
    ("mic", "vad", [(350, 60), (350, 105)], ["audio"], (350, 82), False),
    ("vad", "asr", [(350, 155), (350, 200)], ["speech segments"], (350, 177), False),
    ("asr", "pii1", [(350, 288), (350, 370)], ["transcript, language,", "confidence"], (350, 325), False),
    ("img", "clip", [(690, 60), (690, 105)], ["image"], (690, 82), False),
    ("clip", "vlm", [(690, 177), (690, 232)], ["in scope and sharp: image crop"], (690, 204), False),
    ("vlm", "pii2", [(690, 308), (690, 370)], ["visual description, values, boxes"], (690, 326), False),
    ("clip", "r2", [(815, 141), (900, 141)], ["sharpness", "< 100, or", "no chart"], (857, 141), False),
    ("r2", "img", [(965, 101), (965, 35), (815, 35)], ["control returns:", "new image"], (965, 66), True),
    ("pii1", "r1", [(225, 401), (140, 401)], ["confidence", "< 0.75"], (182, 401), False),
    ("r1", "mic", [(75, 356), (75, 35), (225, 35)], ["control returns:", "new speech", "or button"], (75, 200), True),
    ("pii1", "rail", [(350, 432), (350, 490)], ["redacted transcript"], (350, 461), False),
    ("pii2", "rail", [(690, 432), (690, 490)], ["redacted values, image text"], (690, 461), False),
    ("rail", "stop", [(225, 523), (140, 523)], ["blocked", "input"], (182, 523), False),
    ("rail", "llm", [(520, 556), (520, 615)], ["transcript + chart values"], (520, 585), False),
    ("llm", "val", [(345, 659), (250, 659)], ["JSON", "tool call"], (297, 659), False),
    ("val", "t1", [(57, 695), (57, 765)], ["expression"], (57, 728), False),
    ("val", "t2", [(173, 695), (173, 765)], ["metric, period"], (165, 728), False),
    ("val", "t3", [(235, 695), (235, 728), (320, 728), (320, 765)], ["format"], (285, 728), False),
    ("t1", "pii3", [(57, 815), (57, 865)], ["result"], (57, 840), False),
    ("t2", "pii3", [(173, 815), (173, 865)], ["record + id"], (173, 840), False),
    ("t3", "conf", [(320, 815), (320, 850)], ["request"], (320, 832), False),
    ("pii3", "llm", [(230, 915), (412, 915), (412, 703)], ["redacted", "tool result"], (412, 735), False),
    ("llm", "out", [(610, 703), (610, 780)], ["reply text + evidence"], (610, 741), False),
    ("out", "r3", [(800, 815), (875, 815)], ["no", "evidence"], (836, 815), False),
    ("r3", "mic", [(950, 780), (950, 350), (520, 350), (520, 35), (475, 35)], ["control returns:", "new question"], (950, 600), True),
    ("out", "screen", [(540, 850), (540, 920)], ["reply text + boxes"], (548, 885), False),
    ("out", "tts", [(715, 850), (715, 920)], ["reply text"], (715, 885), False),
    ("out", "log", [(785, 850), (785, 885), (957, 885), (957, 920)], ["turn record"], (880, 885), False),
    ("screen", "user", [(540, 1012), (540, 1066)], ["marked image, table"], (548, 1039), False),
    ("tts", "user", [(750, 1012), (750, 1066)], ["audio"], (750, 1039), False),
]


def text_svg(lines, cx, cy, size, bold_first):
    top = cy - (len(lines) - 1) * LINE / 2
    return "".join(
        f'<text x="{cx}" y="{top + i * LINE:.1f}" font-size="{size}" text-anchor="middle" dominant-baseline="central"'
        f'{" font-weight=\"bold\"" if bold_first and i == 0 else ""}>{escape(line)}</text>'
        for i, line in enumerate(lines)
    )


def make_svg() -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" font-family="Arial, sans-serif" fill="#111">',
        '<defs><marker id="a" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto">'
        '<path d="M0,0 L9,4 L0,8 z" fill="#444"/></marker></defs>',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#fff"/>',
    ]
    for _, _, points, _, _, dashed in EDGES:
        path = " ".join(f"{x},{y}" for x, y in points)
        dash = ' stroke-dasharray="6 4"' if dashed else ""
        parts.append(f'<polyline points="{path}" fill="none" stroke="#444" stroke-width="1.5"{dash} marker-end="url(#a)"/>')
    for _, _, _, lines, (cx, cy), _ in EDGES:
        width = max(map(len, lines)) * LABEL_FONT * 0.49 + 4
        height = len(lines) * LINE - 2
        parts.append(f'<rect x="{cx - width / 2:.1f}" y="{cy - height / 2:.1f}" width="{width:.1f}" height="{height}" fill="#fff"/>')
        parts.append(text_svg(lines, cx, cy, LABEL_FONT, False))
    for kind, x, y, w, h, lines in NODES.values():
        fill, stroke = COLORS[kind]
        radius = 22 if kind == "io" else 5
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        parts.append(text_svg(lines, x + w / 2, y + h / 2, FONT, True))
    return "\n".join(parts) + "\n</svg>\n"


def make_drawio() -> str:
    cells = []
    for name, (kind, x, y, w, h, lines) in NODES.items():
        fill, stroke = COLORS[kind]
        label = escape("<b>" + escape(lines[0]) + "</b>" + "".join("<br>" + escape(line) for line in lines[1:]), quote=True)
        style = f"rounded=1;arcSize={40 if kind == 'io' else 8};html=1;fontSize={FONT};fillColor={fill};strokeColor={stroke};"
        cells.append(f'<mxCell id="{name}" value="{label}" style="{style}" vertex="1" parent="1">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
    for number, (source, target, points, lines, _, dashed) in enumerate(EDGES):
        _, sx, sy, sw, sh, _ = NODES[source]
        _, tx, ty, tw, th, _ = NODES[target]
        (x1, y1), (x2, y2) = points[0], points[-1]
        style = (f"edgeStyle=orthogonalEdgeStyle;html=1;fontSize={LABEL_FONT};strokeColor=#444444;dashed={int(dashed)};"
                 f"exitX={(x1 - sx) / sw:.4f};exitY={(y1 - sy) / sh:.4f};exitDx=0;exitDy=0;"
                 f"entryX={(x2 - tx) / tw:.4f};entryY={(y2 - ty) / th:.4f};entryDx=0;entryDy=0;")
        label = escape("<br>".join(map(escape, lines)), quote=True)
        middle = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in points[1:-1])
        cells.append(f'<mxCell id="e{number}" value="{label}" style="{style}" edge="1" parent="1" source="{source}" target="{target}">'
                     f'<mxGeometry relative="1" as="geometry"><Array as="points">{middle}</Array></mxGeometry></mxCell>')
    return (f'<mxfile><diagram name="ChartTalk architecture"><mxGraphModel pageWidth="{WIDTH}" pageHeight="{HEIGHT}" page="1">'
            '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "\n".join(cells) + "</root></mxGraphModel></diagram></mxfile>\n")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "architecture.svg").write_text(make_svg(), encoding="utf-8")
    (OUT / "architecture.drawio").write_text(make_drawio(), encoding="utf-8")
    print("wrote", OUT / "architecture.svg", "and", OUT / "architecture.drawio")
