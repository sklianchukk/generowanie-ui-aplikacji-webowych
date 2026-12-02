import io

import pytest
from PIL import Image

from src.ai.image_preparation import (
    ImagePreparationError,
    prepare_sketch_image,
)


def _image_bytes(size, mode="RGB", fmt="PNG"):
    buffer = io.BytesIO()
    Image.new(mode, size, "white").save(buffer, format=fmt)
    return buffer.getvalue()


def test_small_image_is_not_resized():
    prepared = prepare_sketch_image(_image_bytes((800, 600)))
    assert (prepared.width, prepared.height) == (800, 600)
    assert prepared.was_resized is False
    assert prepared.mime_type == "image/jpeg"


def test_large_image_is_downscaled_keeping_aspect_ratio():
    prepared = prepare_sketch_image(_image_bytes((4000, 3000), fmt="JPEG"))
    assert prepared.was_resized is True
    assert (prepared.width, prepared.height) == (1600, 1200)
    with Image.open(io.BytesIO(prepared.image_bytes)) as result:
        assert result.size == (1600, 1200)


def test_transparent_image_stays_png():
    prepared = prepare_sketch_image(_image_bytes((100, 100), mode="RGBA"))
    assert prepared.mime_type == "image/png"


def test_file_over_size_limit_is_rejected():
    with pytest.raises(ImagePreparationError, match="too large"):
        prepare_sketch_image(_image_bytes((100, 100)), max_file_size=10)


def test_invalid_image_is_rejected():
    with pytest.raises(ImagePreparationError, match="not a valid image"):
        prepare_sketch_image(b"definitely not an image")


def test_empty_file_is_rejected():
    with pytest.raises(ImagePreparationError, match="empty"):
        prepare_sketch_image(b"")


def test_exif_rotation_is_applied():
    image = Image.new("RGB", (200, 100), "white")
    exif = image.getexif()
    exif[0x0112] = 6  # Orientation: rotate 90° CW
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", exif=exif)
    prepared = prepare_sketch_image(buffer.getvalue())
    assert (prepared.width, prepared.height) == (100, 200)
