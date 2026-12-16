from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps


def photo(path):
    with Image.open(path) as original:
        return np.asarray(ImageOps.exif_transpose(original).convert("RGB"))


def has_capture_exif(path):
    with Image.open(path) as original:
        exif = original.getexif()
        capture = exif.get_ifd(34665)
        return bool(capture.get(36867) or exif.get(306))


def gray(path):
    with Image.open(path) as original:
        return np.asarray(original.convert("L"))


def resize(image, size, interpolation=cv2.INTER_AREA):
    return cv2.resize(image, size, interpolation=interpolation)


def working_image(image, max_side):
    height, width = image.shape[:2]
    if max_side < 200:
        raise ValueError("Ukuran sisi maksimum minimal 200 piksel.")
    if max(image.shape[:2]) <= max_side:
        return image
    scale = max_side / max(height, width)
    return resize(image, (max(1, round(width * scale)), max(1, round(height * scale))))


def trimap_for(path, original_shape, work_shape):
    mask = gray(path)
    if mask.shape not in (original_shape, work_shape):
        raise ValueError(
            f"Ukuran trimap {path} harus sama dengan foto asli atau foto kerja."
        )
    values = set(np.unique(mask))
    if values == {0, 255}:
        return mask.astype(np.float64) / 255
    if not values <= {0, 128, 255} or values != {0, 128, 255}:
        raise ValueError(
            f"Trimap {path} perlu kelas PNG 0, 128, dan 255, atau mask biner 0 dan 255."
        )
    if mask.shape != work_shape:
        mask = resize(mask, work_shape[::-1], cv2.INTER_NEAREST)
    return np.where(mask == 128, 0.5, mask / 255)


def make_trimap(mask, radius):
    if radius < 1 or set(np.unique(mask)) != {0, 255}:
        raise ValueError("Gunakan mask biner 0/255 dan radius >= 1.")
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1,) * 2)
    inner = cv2.erode(mask, kernel, borderType=cv2.BORDER_CONSTANT, borderValue=0)
    outer = cv2.dilate(mask, kernel)
    return np.where(inner == 255, 255, np.where(outer == 0, 0, 128)).astype(np.uint8)


def load_source(image_path, mask_path, max_side, binary_radius=None):
    original = photo(image_path)
    image = working_image(original, max_side)
    trimap = trimap_for(mask_path, original.shape[:2], image.shape[:2])
    if not np.any(trimap == 0.5):
        if binary_radius is None:
            raise ValueError(
                f"Trimap eksperimen {mask_path} membutuhkan wilayah unknown (128)."
            )
        mask = (255 * trimap).astype(np.uint8)
        if mask.shape != image.shape[:2]:
            mask = resize(mask, image.shape[:2][::-1], cv2.INTER_NEAREST)
        trimap = make_trimap(mask, binary_radius)
        trimap = np.where(trimap == 128, 0.5, trimap / 255)
    if set(np.unique(trimap)) != {0, 0.5, 1}:
        raise ValueError(
            "Trimap pada resolusi kerja perlu ketiga kelas. Sesuaikan skala atau perbaiki trimap."
        )
    return image, trimap


def as_u8(image):
    return np.round(np.clip(image, 0, 1) * 255).astype(np.uint8)


def save(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).save(path)
