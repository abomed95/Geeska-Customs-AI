"""Unit tests for image helper functions."""

from __future__ import annotations

from io import BytesIO

import pytest
from PIL import Image

from app.utils.image_helpers import load_uploaded_image


def test_load_uploaded_image_reads_valid_png() -> None:
    image_bytes = BytesIO()
    Image.new("RGB", (24, 24), color="navy").save(image_bytes, format="PNG")
    image_bytes.seek(0)

    loaded_image = load_uploaded_image(image_bytes)

    assert loaded_image.size == (24, 24)
    assert loaded_image.mode == "RGB"


def test_load_uploaded_image_rewinds_before_reading() -> None:
    image_bytes = BytesIO()
    Image.new("RGB", (16, 12), color="white").save(image_bytes, format="PNG")
    _ = image_bytes.read()

    loaded_image = load_uploaded_image(image_bytes)

    assert loaded_image.size == (16, 12)


def test_load_uploaded_image_rejects_invalid_content() -> None:
    invalid_file = BytesIO(b"not-an-image")

    with pytest.raises(ValueError, match="n'est pas une image valide"):
        load_uploaded_image(invalid_file)
