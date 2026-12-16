import json
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from .imaging import as_u8, gray, load_source, make_trimap, photo, working_image


@dataclass
class NotebookCase:
    name: str
    source: np.ndarray
    trimap: np.ndarray
    background: np.ndarray
    zoom: tuple[int, int, int, int]
    placement: tuple[int, int, int] | None
    reference: np.ndarray | None = None
    alpha_reference: np.ndarray | None = None
    alpha_xy: tuple[int, int] | None = None


def synthetic_case():
    """Create a deterministic scene with an independently known alpha matte."""
    height, width = 360, 480
    scale = 3
    mask = np.zeros((height * scale, width * scale), np.uint8)
    branch = np.array(
        [(214, 320), (232, 263), (239, 205), (240, 151), (254, 90), (272, 50)]
    )
    cv2.polylines(mask, [branch * scale], False, 255, 4 * scale, cv2.LINE_AA)
    leaves = [
        ((197, 259), (40, 13), 32, (233, 270)),
        ((273, 237), (42, 12), -22, (235, 250)),
        ((199, 207), (44, 15), 30, (238, 225)),
        ((278, 177), (42, 10), -27, (240, 199)),
        ((207, 149), (38, 12), 42, (241, 176)),
        ((282, 120), (36, 10), -38, (246, 151)),
        ((232, 101), (29, 8), 47, (250, 127)),
        ((279, 75), (25, 8), -52, (257, 101)),
        ((273, 49), (19, 6), -65, (267, 63)),
    ]
    for center, axes, angle, anchor in leaves:
        cv2.line(
            mask,
            tuple(np.array(anchor) * scale),
            tuple(np.array(center) * scale),
            255,
            2 * scale,
            cv2.LINE_AA,
        )
        cv2.ellipse(
            mask,
            tuple(np.array(center) * scale),
            tuple(np.array(axes) * scale),
            angle,
            0,
            360,
            255,
            -1,
            cv2.LINE_AA,
        )

    alpha = cv2.resize(mask, (width, height), interpolation=cv2.INTER_AREA) / 255
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    trimap = make_trimap((alpha >= 0.5).astype(np.uint8) * 255, radius=5)
    rows, columns = np.where(trimap > 0)
    placement = (
        int(columns.min()),
        int(rows.min()),
        int(columns.max() - columns.min() + 1),
    )

    y, x = np.mgrid[0 : 1 : complex(height), 0 : 1 : complex(width)]
    shade = (0.10 * np.sin(17 * x + 4 * y) + 0.13 * (1 - y))[..., None]
    texture = 0.012 * np.cos(135 * x - 56 * y)[..., None]
    foreground = np.array([0.18, 0.43, 0.19]) + shade + texture
    source_background = np.array([0.70, 0.78, 0.86]) - 0.23 * x[..., None]
    source = alpha[..., None] * foreground + (1 - alpha[..., None]) * source_background

    light = np.exp(-((x - 0.75) ** 2 + (y - 0.24) ** 2) / 0.25)[..., None]
    pattern = (0.035 * np.sin(29 * x + 13 * y))[..., None]
    background = np.array([0.45, 0.32, 0.26]) + 0.23 * light + pattern
    target_foreground = foreground * np.array([1.25, 0.86, 0.68]) + 0.04
    reference = (
        alpha[..., None] * target_foreground + (1 - alpha[..., None]) * background
    )

    return NotebookCase(
        name="Contoh sintetis",
        source=as_u8(source),
        trimap=np.where(trimap == 128, 0.5, trimap / 255),
        background=as_u8(background),
        zoom=(154, 68, 172, 152),
        placement=placement,
        reference=as_u8(reference),
        alpha_reference=alpha[56:256, 140:340],
        alpha_xy=(140, 56),
    )


def load_notebook_case(manifest: Path, case_id: str | None):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    settings = data["settings"]
    if case_id is None:
        return synthetic_case(), settings

    cases = {case["id"]: case for case in data["cases"]}
    if case_id not in cases:
        raise ValueError(f"Kasus {case_id!r} tidak ada. Pilihan: {', '.join(cases)}.")
    case = cases[case_id]
    data_root = manifest.parent
    photos = {
        key: data_root / "raw" / item["image"] for key, item in data["photos"].items()
    }
    max_side = settings["max_side"]
    source, trimap = load_source(
        photos[case["source"]], data_root / "annotations" / case["trimap"], max_side
    )
    background = working_image(photo(photos[case["background"]]), max_side)
    reference = None
    if case.get("reference"):
        reference = working_image(photo(photos[case["reference"]]), max_side)
    alpha_reference = alpha_xy = None
    if case.get("alpha_gt"):
        alpha_reference = (
            gray(data_root / "annotations" / case["alpha_gt"]["file"]) / 255
        )
        if alpha_reference.shape != (200, 200):
            raise ValueError("Anotasi alpha harus berukuran 200 × 200.")
        alpha_xy = tuple(case["alpha_gt"]["xy"])
    return NotebookCase(
        name=case_id,
        source=source,
        trimap=trimap,
        background=background,
        zoom=tuple(case["zoom"]),
        placement=tuple(case["placement"]) if case.get("placement") else None,
        reference=reference,
        alpha_reference=alpha_reference,
        alpha_xy=alpha_xy,
    ), settings
