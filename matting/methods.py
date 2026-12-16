from itertools import pairwise

import cv2
import numpy as np
from pymatting import estimate_alpha_cf, estimate_foreground_ml
from scipy.ndimage import distance_transform_edt

from .imaging import resize


def solve_matte(rgb, trimap):
    image = rgb.astype(np.float64) / 255
    alpha = estimate_alpha_cf(image, trimap)
    foreground = estimate_foreground_ml(image, alpha)
    return foreground.astype(np.float32), alpha.astype(np.float32)


def place_foreground(foreground, alpha, trimap, shape, placement):
    rows, cols = np.where(trimap > 0)
    source_box = np.s_[rows.min() : rows.max() + 1, cols.min() : cols.max() + 1]
    crop = foreground[source_box]
    matte = alpha[source_box]
    height, width = shape

    if placement is None:
        scale = 0.65 * min(width / crop.shape[1], height / crop.shape[0])
        target_width = max(1, round(crop.shape[1] * scale))
    else:
        x, y, target_width = placement
    target_height = max(1, round(target_width * crop.shape[0] / crop.shape[1]))
    if placement is None:
        x = (width - target_width) // 2
        y = (height - target_height) // 2
    if (
        target_width < 1
        or min(x, y) < 0
        or x + target_width > width
        or y + target_height > height
    ):
        raise ValueError(
            "Kotak penempatan objek harus berada seluruhnya di dalam latar."
        )

    # Interpolasi warna premultiplied agar piksel transparan tidak ikut mewarnai tepi.
    size = (target_width, target_height)
    interpolation = cv2.INTER_AREA if target_width < crop.shape[1] else cv2.INTER_LINEAR
    scaled_alpha = resize(matte, size, interpolation)
    product = resize(crop * matte[..., None], size, interpolation)
    scaled_fg = np.zeros_like(product)
    np.divide(
        product,
        scaled_alpha[..., None],
        out=scaled_fg,
        where=scaled_alpha[..., None] > 1e-6,
    )

    target = np.s_[y : y + target_height, x : x + target_width]
    canvas = np.zeros((height, width, 3), dtype=np.float32)
    placed_alpha = np.zeros((height, width), dtype=np.float32)
    canvas[target] = scaled_fg
    placed_alpha[target] = scaled_alpha

    # Perpanjang warna objek untuk filter spasial yang melintasi alpha nol.
    outside = placed_alpha <= 1e-6
    if outside.all():
        raise ValueError("Objek hilang pada ukuran penempatan ini.")
    nearest = distance_transform_edt(
        outside, return_distances=False, return_indices=True
    )
    canvas[outside] = canvas[nearest[0][outside], nearest[1][outside]]
    return canvas, placed_alpha


def alpha_blend(foreground, background, alpha, sigma):
    weight = alpha
    if sigma > 0:
        weight = cv2.GaussianBlur(alpha, (0, 0), sigmaX=sigma)
    return weight[..., None] * foreground + (1 - weight[..., None]) * background


def gaussian_pyramid(image, levels):
    pyramid = [image]
    for _ in range(levels - 1):
        pyramid.append(cv2.pyrDown(pyramid[-1]))
    return pyramid


def laplacian_pyramid(image, levels):
    gaussian = gaussian_pyramid(image, levels)
    bands = []
    for fine, coarse in pairwise(gaussian):
        bands.append(fine - cv2.pyrUp(coarse, dstsize=fine.shape[:2][::-1]))
    return bands + [gaussian[-1]]


def pyramid_blend(foreground, background, alpha, levels):
    if levels < 1 or 2 ** (levels - 1) > min(alpha.shape):
        raise ValueError(
            "Jumlah level terlalu besar untuk ukuran citra atau kurang dari 1."
        )
    fg_bands = laplacian_pyramid(foreground, levels)
    bg_bands = laplacian_pyramid(background, levels)
    mixed = []
    for fg, bg, mask in zip(fg_bands, bg_bands, gaussian_pyramid(alpha, levels)):
        weight = mask[..., None]
        mixed.append(weight * fg + (1 - weight) * bg)
    reconstruction = mixed[-1]
    for band in reversed(mixed[:-1]):
        reconstruction = band + cv2.pyrUp(reconstruction, dstsize=band.shape[:2][::-1])
    return np.clip(reconstruction, 0, 1)


def harmonize_lab(foreground, background, alpha, ring_width):
    if ring_width < 1:
        raise ValueError("Lebar cincin latar minimal 1 piksel.")
    fg_region = alpha >= 0.95
    support = alpha > 1e-6
    bg_region = ~support & (distance_transform_edt(~support) <= ring_width)
    if fg_region.sum() < 2 or bg_region.sum() < 2:
        raise ValueError(
            "Harmonisasi perlu interior objek hampir opak dan area latar di sekitarnya."
        )

    fg_lab = cv2.cvtColor(foreground, cv2.COLOR_RGB2Lab)
    bg_lab = cv2.cvtColor(background, cv2.COLOR_RGB2Lab)
    bg_mean, bg_std = bg_lab[bg_region].mean(axis=0), bg_lab[bg_region].std(axis=0)
    fg_mean, fg_std = fg_lab[fg_region].mean(axis=0), fg_lab[fg_region].std(axis=0)
    gain = bg_std / np.maximum(fg_std, 1e-3)
    corrected = (fg_lab - fg_mean) * gain + bg_mean
    adjusted = np.clip(cv2.cvtColor(corrected, cv2.COLOR_Lab2RGB), 0, 1)
    adjusted_lab = cv2.cvtColor(adjusted, cv2.COLOR_RGB2Lab)[fg_region]
    return adjusted, {
        "fg_pixels": int(fg_region.sum()),
        "bg_pixels": int(bg_region.sum()),
        "mean_before": abs(fg_mean - bg_mean),
        "std_before": abs(fg_std - bg_std),
        "mean_after": abs(adjusted_lab.mean(axis=0) - bg_mean),
        "std_after": abs(adjusted_lab.std(axis=0) - bg_std),
    }


def composites(foreground, background, alpha, levels, sigma, ring):
    adjusted, lab = harmonize_lab(foreground, background, alpha, ring)
    return (
        {
            "alpha": alpha_blend(foreground, background, alpha, sigma),
            "pyramid": pyramid_blend(foreground, background, alpha, levels),
            "alpha_lab": alpha_blend(adjusted, background, alpha, sigma),
            "pyramid_lab": pyramid_blend(adjusted, background, alpha, levels),
        },
        adjusted,
        lab,
    )
