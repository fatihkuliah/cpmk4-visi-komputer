import csv
import html
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .evaluation import LABELS, write_csv
from .imaging import save


def grid(path, panels, columns=3):
    tile_width, tile_height = 350, 250
    canvas = Image.new(
        "RGB",
        (columns * tile_width, ((len(panels) + columns - 1) // columns) * tile_height),
        "#101c2a",
    )
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=17)
    for index, (label, image) in enumerate(panels):
        left = index % columns * tile_width
        top = index // columns * tile_height
        panel = Image.fromarray(image).convert("RGB")
        panel.thumbnail((tile_width - 16, tile_height - 37), Image.Resampling.LANCZOS)
        canvas.paste(
            panel,
            (
                left + (tile_width - panel.width) // 2,
                top + 31 + (tile_height - 37 - panel.height) // 2,
            ),
        )
        draw.text((left + 8, top + 5), label, fill="white", font=font)
    canvas.save(path)


def cut(image, box):
    x, y, w, h = box
    height, width = image.shape[:2]
    if min(x, y) < 0 or min(w, h) < 1 or x + w > width or y + h > height:
        raise ValueError(f"Crop {box} berada di luar citra {width} × {height}.")
    return image[y : y + h, x : x + w]


def plot_ablation(path, rows):
    figure, axes = plt.subplots(1, 3, figsize=(10, 3), layout="constrained")
    labels = [
        ("psnr_db", "PSNR (dB)"),
        ("ssim", "SSIM"),
        ("lpips_alex", "LPIPS (AlexNet)"),
    ]
    for axis, (metric, label) in zip(axes, labels):
        for case in sorted({row["case"] for row in rows}):
            records = [row for row in rows if row["case"] == case]
            x = [row["levels"] for row in records]
            y = [row[metric] for row in records]
            axis.plot(x, y, "o-", label=case)
            if metric == "psnr_db":
                for level, value in zip(x, y):
                    if np.isinf(value):
                        axis.text(
                            level,
                            0.97,
                            "∞",
                            transform=axis.get_xaxis_transform(),
                            ha="center",
                            va="top",
                        )
            axis.set_xticks(x)
        axis.set(xlabel="Jumlah level", ylabel=label)
        axis.grid(alpha=0.25)
    if len({row["case"] for row in rows}) > 1:
        axes[-1].legend()
    figure.savefig(path, dpi=180)
    plt.close(figure)


def write_survey(output, examples, seed):
    cases = list(examples)
    random.Random(seed).shuffle(cases)
    root = output / "survey"
    root.mkdir(exist_ok=True)
    key, sections = [], []
    for index, case in enumerate(cases, 1):
        case_code = f"S{index:02d}"
        methods = list(LABELS)
        random.Random(f"{seed}:{case}").shuffle(methods)
        cards = []
        for choice, method in zip("ABCD", methods):
            name = f"{case_code}_{choice}.png"
            image = Image.fromarray(examples[case][method])
            image.thumbnail((640, 640))
            save(root / name, np.asarray(image))
            cards.append(
                f'<figure><img src="{name}" alt="Opsi {choice}"><figcaption>{choice}</figcaption></figure>'
            )
            key.append(
                {
                    "case_code": case_code,
                    "choice": choice,
                    "case": case,
                    "method": method,
                }
            )
        sections.append(
            f"<section><h2>{html.escape(case_code)}</h2><div>{''.join(cards)}</div></section>"
        )
    (root / "index.html").write_text(
        '<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        "<title>Penilaian realisme komposit</title><style>"
        "body{font:17px system-ui;margin:2rem auto;max-width:1100px;padding:0 1rem;color:#172535}"
        "section>div{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}"
        "figure{margin:0}img{width:100%;display:block}figcaption{text-align:center;font-weight:bold}</style>"
        "<h1>Penilaian realisme komposit</h1>"
        "<p>Pilih satu gambar paling realistis per set. Pertimbangkan tepi objek, warna, dan kesesuaian cahaya. "
        "Kirim kode set dan huruf pilihan kepada pengumpul data.</p>"
        + "".join(sections)
        + "</html>",
        encoding="utf-8",
    )
    write_csv(output / "survey_key.csv", key)


def tally_votes(output: Path, vote_file: Path):
    with (output / "survey_key.csv").open(newline="", encoding="utf-8") as stream:
        key = {
            (row["case_code"], row["choice"]): (row["case"], row["method"])
            for row in csv.DictReader(stream)
        }
    people = set()
    counts = dict.fromkeys(key.values(), 0)
    cases = {case_code for case_code, _ in key}
    with vote_file.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            respondent, case, choice = (
                row[field].strip() for field in ("respondent", "case_code", "choice")
            )
            if (
                not respondent
                or (case, choice) not in key
                or (respondent, case) in people
            ):
                raise ValueError(f"Suara tidak valid atau ganda: {row}")
            people.add((respondent, case))
            counts[key[case, choice]] += 1
    total = len({respondent for respondent, _ in people})
    if total < 5 or len(people) != total * len(cases):
        raise ValueError("Perlu minimal 5 responden dengan satu pilihan di setiap set.")
    write_csv(
        output / "survey_votes.csv",
        [
            {"case": case, "method": method, "votes": count, "respondents": total}
            for (case, method), count in sorted(counts.items())
        ],
    )
    write_csv(
        output / "survey_totals.csv",
        [
            {
                "method": method,
                "votes": sum(
                    count
                    for (_, method_id), count in counts.items()
                    if method_id == method
                ),
                "respondents": total,
                "sets": len(cases),
            }
            for method in LABELS
        ],
    )
