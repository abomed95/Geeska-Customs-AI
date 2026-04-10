"""Image conversion and persistence helpers."""

from __future__ import annotations

from io import BytesIO
from datetime import datetime
from pathlib import Path
from typing import BinaryIO

import cv2
import numpy as np
from PIL import Image, UnidentifiedImageError

from app.utils.config import UPLOADS_DIR, ensure_runtime_dirs


def pil_to_bgr(image: Image.Image) -> np.ndarray:
    """Convert a PIL image into an OpenCV BGR ndarray."""
    rgb_image = image.convert("RGB")
    return cv2.cvtColor(np.array(rgb_image), cv2.COLOR_RGB2BGR)


def bgr_to_rgb(image: np.ndarray) -> np.ndarray:
    """Convert a BGR OpenCV image to RGB for display."""
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def load_uploaded_image(file_obj: BinaryIO) -> Image.Image:
    """Load a Streamlit upload or camera file into a validated PIL image.

    Streamlit may reuse uploaded-file objects across reruns. Reading the bytes
    into memory avoids issues caused by a cursor left at the end of the stream.
    """
    if hasattr(file_obj, "seek"):
        file_obj.seek(0)

    raw_bytes = file_obj.read()
    if not raw_bytes:
        raise ValueError("Le fichier image est vide ou inaccessible.")

    try:
        with Image.open(BytesIO(raw_bytes)) as probe_image:
            probe_image.verify()
        with Image.open(BytesIO(raw_bytes)) as loaded_image:
            return loaded_image.convert("RGB").copy()
    except UnidentifiedImageError as exc:
        raise ValueError(
            "Le fichier fourni n'est pas une image valide ou son format est corrompu."
        ) from exc


def save_uploaded_file(file_obj: BinaryIO, original_name: str) -> Path:
    """Persist an uploaded image to the local runtime folder."""
    ensure_runtime_dirs()
    suffix = Path(original_name).suffix or ".jpg"
    safe_name = Path(original_name).stem.replace(" ", "_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = UPLOADS_DIR / f"{timestamp}_{safe_name}{suffix}"

    if hasattr(file_obj, "seek"):
        file_obj.seek(0)
    with output_path.open("wb") as output_stream:
        if hasattr(file_obj, "getbuffer"):
            output_stream.write(file_obj.getbuffer())
        else:
            output_stream.write(file_obj.read())

    return output_path


def save_camera_image(image: Image.Image, filename_prefix: str = "camera_capture") -> Path:
    """Persist a camera capture from Streamlit."""
    ensure_runtime_dirs()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = UPLOADS_DIR / f"{timestamp}_{filename_prefix}.jpg"
    image.convert("RGB").save(output_path, format="JPEG", quality=95)
    return output_path
