"""Web UI demo: python app.py lalu buka http://127.0.0.1:7860.

Hanya antarmuka; metodenya dari matting/ (sama dengan run_all.py dan notebook).
"""

from pathlib import Path

import cv2
import gradio as gr
import numpy as np
from PIL import Image, ImageOps

from matting.imaging import make_trimap, working_image
from run_all import run_case

MAX_SIDE = 1200


def to_trimap(mask, radius):
    if set(np.unique(mask)) <= {0, 255}:
        mask = make_trimap(mask, radius)
    else:
        mask = np.where(mask > 200, 255, np.where(mask < 50, 0, 128)).astype(np.uint8)
    return np.where(mask == 128, 0.5, mask / 255)


def assign_files(files):
    """Drop 3 file sekaligus: nama berisi mask/trimap -> mask, latar/background/bg -> latar, sisanya foto."""
    slots = {"foto": None, "mask": None, "latar": None}
    for f in files or []:
        name = Path(f).stem.lower()
        key = "mask" if any(k in name for k in ("mask", "trimap")) else (
            "latar" if any(k in name for k in ("latar", "background", "bg")) else "foto")
        img = ImageOps.exif_transpose(Image.open(f))
        slots[key] = np.asarray(img.convert("L" if key == "mask" else "RGB"))
    return [gr.update() if v is None else v for v in slots.values()]


def process(photo, mask, background, levels, feather, ring, radius, width, cx, bottom):
    if photo is None or mask is None or background is None:
        raise gr.Error("Unggah foto, mask/trimap, dan latar.")
    image = working_image(photo, MAX_SIDE)
    mask = cv2.resize(mask, image.shape[1::-1], interpolation=cv2.INTER_NEAREST)
    trimap = to_trimap(mask, int(radius))
    bg = working_image(background, MAX_SIDE)

    rows, cols = np.where(trimap > 0)
    aspect = (np.ptp(rows) + 1) / (np.ptp(cols) + 1)
    H, W = bg.shape[:2]
    tw = min(int(width * W), int(H / aspect))
    th = round(tw * aspect)
    x = int(np.clip(cx * W - tw / 2, 0, W - tw))
    y = int(np.clip(bottom * H - th, 0, H - th))

    alpha, _, _, results, _ = run_case(image, trimap, bg, [x, y, tw], int(levels), feather, int(ring))
    return (
        (alpha * 255).astype(np.uint8),
        results["alpha"],
        results["pyramid"],
        results["alpha_lab"],
        results["pyramid_lab"],
    )


with gr.Blocks(title="Matting & Compositing · 5054241007") as ui:
    gr.Markdown("## Matting & Compositing — closed-form matting, feathering, Laplacian pyramid, harmonisasi Lab")
    drop = gr.File(label="Drag & drop foto, mask, dan latar sekaligus (nama file berisi 'mask' dan 'latar'/'bg')",
                   file_count="multiple", file_types=["image"])
    with gr.Row():
        photo = gr.Image(label="Foto objek", type="numpy", image_mode="RGB", format="png")
        mask = gr.Image(label="Mask / trimap", type="numpy", image_mode="L", format="png")
        background = gr.Image(label="Latar", type="numpy", image_mode="RGB", format="png")
    with gr.Row():
        with gr.Column():
            levels = gr.Slider(1, 6, value=4, step=1, label="Level piramida")
            feather = gr.Slider(0, 6, value=1.5, step=0.5, label="Feather σ")
            ring = gr.Slider(4, 80, value=24, step=4, label="Cincin Lab (px)")
            radius = gr.Slider(2, 30, value=10, step=1, label="Pita mask biner (px)")
        with gr.Column():
            width = gr.Slider(0.1, 1, value=0.6, step=0.05, label="Lebar objek (× lebar latar)")
            cx = gr.Slider(0, 1, value=0.5, step=0.05, label="Posisi tengah x")
            bottom = gr.Slider(0.1, 1, value=0.9, step=0.05, label="Posisi bawah y")
            run = gr.Button("Proses", variant="primary")
    with gr.Row():
        outputs = [
            gr.Image(label="Alpha"),
            gr.Image(label="Alpha + feather"),
            gr.Image(label="Laplacian pyramid"),
            gr.Image(label="Feather + Lab"),
            gr.Image(label="Pyramid + Lab"),
        ]
    gr.Examples(
        [
            [f"demo/{name}/foto.jpg", f"demo/{name}/mask.png", f"demo/{name}/latar.jpg", w, x, y]
            for name, w, x, y in [
                ("1_burung_gelap", 0.5, 0.5, 0.9),
                ("2_mahkota_roster", 0.55, 0.5, 0.95),
                ("3_tumbler_sofa", 0.35, 0.5, 0.95),
                ("4_rubik_meja", 0.25, 0.5, 0.8),
                ("5_unta_gelap", 0.55, 0.45, 0.95),
            ]
        ],
        [photo, mask, background, width, cx, bottom],
        label="Contoh input demo",
    )
    drop.upload(assign_files, drop, [photo, mask, background])
    run.click(process, [photo, mask, background, levels, feather, ring, radius, width, cx, bottom], outputs)

if __name__ == "__main__":
    ui.launch()
