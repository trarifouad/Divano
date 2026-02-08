"""
File Utilities - Backup ZIP, photo handling
"""

import os
import shutil
from pathlib import Path
from PIL import Image
from config.settings import Settings


def save_photo(source_path: str, series_id: int) -> str:
    """
    Save a photo for a series
    Returns the saved photo path
    """
    Settings.ensure_directories()

    # Get file extension
    ext = Path(source_path).suffix

    # Generate filename
    filename = f"series_{series_id}_photo{ext}"
    dest_path = Path(Settings.PHOTO_PATH) / filename

    # Resize and save image
    try:
        with Image.open(source_path) as img:
            # Resize if too large
            max_size = (1920, 1920)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)

            # Save
            img.save(dest_path, quality=85, optimize=True)

        return str(dest_path)
    except Exception as e:
        # If image processing fails, just copy the file
        shutil.copy2(source_path, dest_path)
        return str(dest_path)


def delete_photo(photo_path: str) -> bool:
    """Delete a photo file"""
    try:
        if os.path.exists(photo_path):
            os.remove(photo_path)
            return True
        return False
    except Exception:
        return False


def get_file_size_mb(file_path: str) -> float:
    """Get file size in MB"""
    if not os.path.exists(file_path):
        return 0.0

    size_bytes = os.path.getsize(file_path)
    return size_bytes / (1024 * 1024)


def validate_photo_size(file_path: str) -> bool:
    """Validate that photo is within size limit"""
    size_mb = get_file_size_mb(file_path)
    return size_mb <= Settings.MAX_PHOTO_SIZE_MB
