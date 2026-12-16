import csv

import numpy as np
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

LABELS = {
    "alpha": "Alpha + feather",
    "pyramid": "Laplacian pyramid",
    "alpha_lab": "Alpha + feather + Lab",
    "pyramid_lab": "Laplacian pyramid + Lab",
}


def alpha_metrics(estimate, annotation, unknown):
    difference = (estimate - annotation)[unknown]
    if difference.size == 0:
        raise ValueError("Crop anotasi harus memuat piksel unknown dari trimap.")
    return {
        "unknown_pixels": difference.size,
        "sad": np.abs(difference).sum(),
        "mse": np.square(difference).mean(),
    }


def lpips_model():
    import lpips

    return lpips.LPIPS(net="alex", verbose=False).cpu().eval()


def composite_metrics(prediction, reference, model):
    import torch

    if prediction.shape != reference.shape or min(reference.shape[:2]) < 64:
        raise ValueError(
            "PSNR/SSIM/LPIPS perlu acuan sejajar berukuran sama, minimal 64 × 64."
        )

    def tensor(image):
        return (
            torch.from_numpy(np.ascontiguousarray(image.transpose(2, 0, 1))).float()[
                None
            ]
            / 127.5
            - 1
        )

    psnr = float("inf")
    if np.any(prediction != reference):
        psnr = peak_signal_noise_ratio(reference, prediction, data_range=255)
    with torch.inference_mode():
        distance = model(tensor(prediction), tensor(reference)).item()
    return {
        "psnr_db": psnr,
        "ssim": structural_similarity(
            reference, prediction, channel_axis=-1, data_range=255
        ),
        "lpips_alex": distance,
    }


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"Tidak ada baris untuk {path}.")
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
