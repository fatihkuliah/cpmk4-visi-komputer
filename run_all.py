import argparse
import json
import random
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from numba import set_num_threads

from matting.evaluation import (
    LABELS,
    alpha_metrics,
    composite_metrics,
    lpips_model,
    write_csv,
)
from matting.imaging import (
    as_u8,
    gray,
    has_capture_exif,
    load_source,
    photo,
    save,
    working_image,
)
from matting.methods import composites, place_foreground, pyramid_blend, solve_matte
from matting.report import cut, grid, plot_ablation, tally_votes, write_survey

ROOT = Path(__file__).resolve().parent
LEVELS = (1, 2, 4, 6)
SEED = 5054241007 % (2**32)


def setup():
    random.seed(SEED)
    np.random.seed(SEED)
    cv2.setRNGSeed(SEED)
    cv2.setNumThreads(2)
    set_num_threads(2)


def run_case(image, trimap, background, placement, levels, sigma, ring):
    foreground, alpha = solve_matte(image, trimap)
    placed, placed_alpha = place_foreground(
        foreground, alpha, trimap, background.shape[:2], placement
    )
    bg = background.astype(np.float32) / 255
    variants, adjusted, lab = composites(placed, bg, placed_alpha, levels, sigma, ring)
    return (
        alpha,
        placed_alpha,
        adjusted,
        {name: as_u8(result) for name, result in variants.items()},
        lab,
    )


def demo(args):
    image, trimap = load_source(args.image, args.mask, args.max_side, args.mask_radius)
    bg = (
        working_image(photo(args.background), args.max_side)
        if args.background
        else np.full_like(image, (208, 217, 226))
    )
    alpha, placed, _, results, _ = run_case(
        image, trimap, bg, args.placement, args.levels, args.feather, args.ring
    )
    args.out.mkdir(parents=True, exist_ok=True)
    save(args.out / "matte.png", as_u8(alpha))
    save(args.out / "alpha_placed.png", as_u8(placed))
    for name, result in results.items():
        save(args.out / f"{name}.png", result)
    grid(
        args.out / "grid.png",
        [
            ("Sumber", image),
            ("Trimap", as_u8(trimap)),
            ("Latar", bg),
            *[(LABELS[name], result) for name, result in results.items()],
        ],
    )


def input_path(data_root, folder, name):
    base = (data_root / folder).resolve()
    path = (base / name).resolve()
    if not path.is_relative_to(base):
        raise ValueError(f"Path harus berada dalam {folder}: {name}")
    return path


def raw_file(data_root, name):
    path = input_path(data_root, "raw", name)
    if path.name.lower().startswith("ext_"):
        raise ValueError(f"Data personal memakai foto sendiri: {name}")
    return path


def validate_dataset(data, data_root):
    photos = data["photos"]
    cases = data["cases"]
    if len(photos) < 10:
        raise ValueError(
            "Manifest perlu minimal 10 foto asli, masing-masing dengan frame NRP."
        )
    if len(
        {obj["image"] for obj in photos.values()}
        | {obj["frame"] for obj in photos.values()}
    ) != 2 * len(photos):
        raise ValueError("Berkas foto utama dan frame harus unik untuk tiap entri.")
    source_ids = {case["source"] for case in cases}
    if sum(photos[pid]["fine_edge"] for pid in source_ids) < 2:
        raise ValueError("Perlu dua foto sumber bertepi halus berbeda.")
    if (
        len(
            {
                (case["source"], case["background"])
                for case in cases
                if case["lighting_mismatch"]
            }
        )
        < 2
    ):
        raise ValueError("Perlu dua pasangan berbeda dengan kontras pencahayaan.")
    if not any(case.get("reference") for case in cases):
        raise ValueError("Perlu minimal satu komposit dengan foto acuan nyata.")
    if len({case["id"] for case in cases if case.get("alpha_gt")}) < 2:
        raise ValueError("Perlu minimal dua crop anotasi alpha pada dua kasus.")
    ids = [case["id"] for case in cases]
    if len(set(ids)) != len(ids) or any(
        not re.fullmatch(r"[A-Za-z0-9_-]+", name) for name in ids
    ):
        raise ValueError(
            "ID setiap kasus harus unik dan hanya terdiri dari huruf, angka, - atau _."
        )
    for pid, details in photos.items():
        for kind in ("image", "frame"):
            path = raw_file(data_root, details[kind])
            if not path.is_file():
                raise ValueError(f"Berkas {kind} untuk {pid} belum ada di {path}.")
            if not has_capture_exif(path):
                raise ValueError(
                    f"EXIF tanggal pemotretan belum terbaca pada {path}. Gunakan berkas asli."
                )

    for case in cases:
        for role in ("source", "background", "reference"):
            if case.get(role) and case[role] not in photos:
                raise ValueError(f"ID foto {case[role]!r} tidak terdaftar pada photos.")
        roles = [
            case[role]
            for role in ("source", "background", "reference")
            if case.get(role)
        ]
        if len(roles) != len(set(roles)):
            raise ValueError(
                f"Kasus {case['id']} perlu foto berbeda untuk setiap peran."
            )
        paths = [input_path(data_root, "annotations", case["trimap"])]
        if case.get("alpha_gt"):
            paths.append(input_path(data_root, "annotations", case["alpha_gt"]["file"]))
        for path in paths:
            if not path.is_file():
                raise ValueError(f"Anotasi belum ditemukan: {path}")


def add_alpha_report(rows, data_root, case, root, image, trimap, alpha):
    item = case["alpha_gt"]
    box = (*item["xy"], 200, 200)
    gt = gray(input_path(data_root, "annotations", item["file"]))
    if gt.shape != (200, 200):
        raise ValueError(f"Anotasi alpha harus tepat 200 × 200: {item['file']}")
    predicted = cut(alpha, box)
    unknown = cut(trimap, box) == 0.5
    rows.append(
        {
            "case": case["id"],
            "x": box[0],
            "y": box[1],
            **alpha_metrics(predicted, gt / 255, unknown),
        }
    )
    grid(
        root / "alpha_evaluation.png",
        [
            ("Crop sumber", cut(image, box)),
            ("Wilayah unknown", as_u8(unknown)),
            ("Alpha acuan manual", gt),
            ("Alpha prediksi", as_u8(predicted)),
            ("Galat absolut unknown", as_u8(np.abs(predicted - gt / 255) * unknown)),
        ],
    )


def experiment(args):
    data_root = args.manifest.resolve().parent
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    validate_dataset(data, data_root)
    output = args.out
    output.mkdir(parents=True, exist_ok=True)
    settings = data["settings"]
    max_side = settings["max_side"]
    originals = {}
    for pid, details in data["photos"].items():
        originals[pid] = raw_file(data_root, details["image"])
    collage = []
    for pid, details in data["photos"].items():
        collage.extend(
            [
                (pid + " | foto", working_image(photo(originals[pid]), 350)),
                (
                    pid + " | frame NRP",
                    working_image(photo(raw_file(data_root, details["frame"])), 350),
                ),
            ]
        )
    grid(output / "data_personal.png", collage, columns=4)
    del collage

    import torch

    torch.manual_seed(SEED)
    torch.set_num_threads(2)
    model = lpips_model()
    alpha_rows, cmp_rows, lab_rows, abl_rows, survey = [], [], [], [], {}
    for case in data["cases"]:
        name = case["id"]
        print(f"Memproses {name} ...", flush=True)
        root = output / name
        root.mkdir(exist_ok=True)
        source, trimap = load_source(
            originals[case["source"]],
            input_path(data_root, "annotations", case["trimap"]),
            max_side,
        )
        bg = working_image(photo(originals[case["background"]]), max_side)
        alpha, placed, adjusted, results, lab = run_case(
            source,
            trimap,
            bg,
            case.get("placement"),
            settings["levels"],
            settings["feather"],
            settings["ring"],
        )
        if case.get("survey", True):  # kasus tambahan setelah survei ditutup tidak masuk set buta
            survey[name] = results
        save(root / "matte.png", as_u8(alpha))
        for method, result in results.items():
            save(root / f"{method}.png", result)
        panels = [(LABELS[method], result) for method, result in results.items()]

        if case.get("alpha_gt"):
            add_alpha_report(alpha_rows, data_root, case, root, source, trimap, alpha)
        if case.get("reference"):
            ref = working_image(photo(originals[case["reference"]]), max_side)
            panels.append(("Acuan foto nyata", ref))
            for method, result in results.items():
                cmp_rows.append(
                    {
                        "case": name,
                        "method": method,
                        **composite_metrics(result, ref, model),
                    }
                )
            ablation_panels = [("Acuan foto nyata", cut(ref, case["zoom"]))]
            for level in LEVELS:
                result = as_u8(
                    pyramid_blend(adjusted, bg.astype(np.float32) / 255, placed, level)
                )
                save(root / f"ablation_{level}.png", result)
                ablation_panels.append((f"{level} level", cut(result, case["zoom"])))
                abl_rows.append(
                    {
                        "case": name,
                        "levels": level,
                        **composite_metrics(result, ref, model),
                    }
                )
            grid(root / "ablation_zoom.png", ablation_panels)

        for channel, idx in zip("Lab", range(3)):
            lab_rows.append(
                {
                    "case": name,
                    "channel": channel,
                    "fg_pixels": lab["fg_pixels"],
                    "bg_pixels": lab["bg_pixels"],
                    **{
                        key: lab[key][idx]
                        for key in (
                            "mean_before",
                            "mean_after",
                            "std_before",
                            "std_after",
                        )
                    },
                }
            )
        grid(
            root / "grid.png",
            [
                ("Sumber", source),
                ("Trimap", as_u8(trimap)),
                ("Latar target", bg),
                *panels,
            ],
        )
        grid(
            root / "zoom.png",
            [
                (label, cut(image, case["zoom"]))
                for label, image in [
                    ("Latar target", bg),
                    ("Alpha di posisi target", as_u8(placed)),
                    *panels,
                ]
            ],
        )

    for name, rows in [
        ("alpha_metrics", alpha_rows),
        ("composite_metrics", cmp_rows),
        ("lab_differences", lab_rows),
        ("ablation", abl_rows),
    ]:
        write_csv(output / f"{name}.csv", rows)
    plot_ablation(output / "ablation.png", abl_rows)
    write_survey(output, survey, SEED)
    votes = args.votes or (ROOT / "data" / "votes.csv")
    if args.votes or votes.exists():
        tally_votes(output, votes)
    print(f"Tabel dan gambar tersimpan di {output}.")


def main():
    parser = argparse.ArgumentParser(
        description="CPMK 4 Track M. Jalankan tanpa subperintah untuk eksperimen."
    )
    parser.add_argument("--manifest", type=Path, default=ROOT / "data" / "dataset.json")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument(
        "--votes", type=Path, help="CSV tanggapan buta (bawaan: data/votes.csv bila ada)."
    )
    commands = parser.add_subparsers(dest="command")
    preview = commands.add_parser(
        "demo", help="Jalankan metode pada foto dan mask baru."
    )
    preview.add_argument("image", type=Path)
    preview.add_argument(
        "mask", type=Path, help="PNG trimap 0/128/255 atau mask biner 0/255."
    )
    preview.add_argument(
        "--background", type=Path, help="Latar target. Default abu kebiruan."
    )
    preview.add_argument("--placement", nargs=3, type=int, metavar=("X", "Y", "WIDTH"))
    preview.add_argument("--max-side", type=int, default=800)
    preview.add_argument("--levels", type=int, default=4)
    preview.add_argument("--feather", type=float, default=1.5)
    preview.add_argument("--ring", type=int, default=24)
    preview.add_argument("--mask-radius", type=int, default=6)
    preview.add_argument("--out", type=Path, default=argparse.SUPPRESS)
    commands.add_parser(
        "download-weights", help="Unduh/cache bobot AlexNet untuk LPIPS."
    )
    args = parser.parse_args()

    try:
        setup()
        if args.command == "download-weights":
            lpips_model()
        elif args.command == "demo":
            if not np.isfinite(args.feather) or args.feather < 0:
                parser.error("--feather harus berhingga dan >= 0.")
            args.out = args.out or ROOT / "output" / "demo"
            demo(args)
            print(f"Hasil demo tersimpan di {args.out}.")
        else:
            args.out = args.out or ROOT / "output" / "experiment"
            experiment(args)
    except (
        OSError,
        ValueError,
        IndexError,
        KeyError,
        TypeError,
        RuntimeError,
    ) as error:
        print(f"Gagal: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
