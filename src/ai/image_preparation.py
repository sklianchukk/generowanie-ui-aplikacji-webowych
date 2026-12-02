from __future__ import annotations

import io
from dataclasses import dataclass

from PIL import Image, ImageOps, UnidentifiedImageError

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB upload limit
MAX_IMAGE_SIDE_PX = 1600  # Larger photos are downscaled before sending to the model
_JPEG_QUALITY = 90


class ImagePreparationError(ValueError):
    """Raised when an uploaded sketch cannot be used as model input."""


@dataclass(frozen=True)
class PreparedImage:
    """Sketch image ready to be sent to the multimodal model."""

    image_bytes: bytes
    mime_type: str
    width: int
    height: int
    was_resized: bool


def prepare_sketch_image(
    image_bytes: bytes,
    max_file_size: int = MAX_FILE_SIZE_BYTES,
    max_side: int = MAX_IMAGE_SIDE_PX,
) -> PreparedImage:
    """Validate the upload, fix EXIF rotation and downscale images above max_side."""
    if not image_bytes:
        raise ImagePreparationError("The uploaded file is empty.")
    if len(image_bytes) > max_file_size:
        limit_mb = max_file_size / (1024 * 1024)
        raise ImagePreparationError(
            f"The file is too large ({len(image_bytes) / (1024 * 1024):.1f} MB). "
            f"Maximum size is {limit_mb:.0f} MB."
        )

    try:
        with Image.open(io.BytesIO(image_bytes)) as source:
            source.load()
            image = ImageOps.exif_transpose(source)
    except (UnidentifiedImageError, OSError) as exc:
        raise ImagePreparationError("The file is not a valid image.") from exc

    was_resized = max(image.size) > max_side
    if was_resized:
        # thumbnail() keeps the aspect ratio and only ever shrinks the image.
        image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)

    has_alpha = image.mode in ("RGBA", "LA") or (
        image.mode == "P" and "transparency" in image.info
    )
    buffer = io.BytesIO()
    if has_alpha:
        image.convert("RGBA").save(buffer, format="PNG", optimize=True)
        mime_type = "image/png"
    else:
        image.convert("RGB").save(buffer, format="JPEG", quality=_JPEG_QUALITY)
        mime_type = "image/jpeg"

    return PreparedImage(
        image_bytes=buffer.getvalue(),
        mime_type=mime_type,
        width=image.width,
        height=image.height,
        was_resized=was_resized,
    )
