"""Convert images between HEIC/HEIF and common formats (JPG, PNG, WEBP).

Examples:
    python PHOTO.py photo.jpg                  # -> photo.heic
    python PHOTO.py photo.jpg photo.heic       # explicit output path
    python PHOTO.py photo.heic photo.jpg       # HEIC -> JPG
    python PHOTO.py photo.heic --format png    # -> photo.png
    python PHOTO.py photo.png --quality 90     # JPEG/HEIC quality
    python PHOTO.py photo.jpg --dry-run        # print the target without writing
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image
from pillow_heif import register_heif_opener

__version__ = "1.1.0"

# Register HEIF/HEIC support with Pillow
register_heif_opener()

# Pillow save format for each supported extension
FORMAT_BY_EXT = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".webp": "WEBP",
    ".heic": "HEIF",
    ".heif": "HEIF",
}

# Default extension for each save format
EXT_BY_FORMAT = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp",
    "HEIF": ".heic",
}

# Formats that accept a quality parameter
LOSSY_FORMATS = {"JPEG", "WEBP", "HEIF"}


def _normalize_format(value: str) -> str:
    """Turn user input like 'heic', '.jpg' or 'JPEG' into a Pillow format."""
    key = value.strip().lower()
    if not key.startswith("."):
        key = "." + key
    if key not in FORMAT_BY_EXT:
        supported = ", ".join(sorted(FORMAT_BY_EXT))
        raise ValueError(f"Unsupported format '{value}'. Supported: {supported}")
    return FORMAT_BY_EXT[key]


def convert_image(
    source: str | Path,
    output: str | Path | None = None,
    fmt: str | None = None,
    quality: int = 95,
    dry_run: bool = False,
) -> Path:
    """Convert *source* to another image format and return the output path.

    If *output* is omitted, the output is written next to the source with a
    matching extension: JPG/PNG/WEBP become HEIC by default, and HEIC becomes JPG.

    When *dry_run* is true, the arguments are validated and the resolved output
    path is returned without creating any directories or writing a file.
    """
    source = Path(source)
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")

    src_format = FORMAT_BY_EXT.get(source.suffix.lower())
    if src_format is None:
        supported = ", ".join(sorted(FORMAT_BY_EXT))
        raise ValueError(
            f"Unsupported input extension '{source.suffix}' for {source.name}. "
            f"Supported: {supported}"
        )

    if fmt is not None:
        target_format = _normalize_format(fmt)
    elif output is not None:
        target_format = FORMAT_BY_EXT.get(Path(output).suffix.lower())
        if target_format is None:
            raise ValueError(
                f"Cannot infer format from '{output}'. Use --format to set it."
            )
    else:
        target_format = "JPEG" if src_format == "HEIF" else "HEIF"

    if output is None:
        output = source.with_suffix(EXT_BY_FORMAT[target_format])
    output = Path(output)

    if output.resolve() == source.resolve():
        raise ValueError("Input and output paths must be different.")

    if dry_run:
        return output

    output.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source) as img:
        # Modes such as RGBA/P/LA are not accepted by the JPEG encoder.
        if target_format == "JPEG" and img.mode not in ("RGB", "L"):
            img = img.convert("RGB")

        save_kwargs = {}
        if target_format in LOSSY_FORMATS:
            save_kwargs["quality"] = quality
        if target_format == "JPEG":
            save_kwargs["optimize"] = True

        img.save(output, format=target_format, **save_kwargs)

    return output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert images between HEIC/HEIF, JPG, PNG, and WEBP."
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument("input", help="Path to the input image")
    parser.add_argument(
        "output",
        nargs="?",
        help="Path to the output image (optional; derived from the input name)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["heic", "heif", "jpg", "jpeg", "png", "webp"],
        help="Output format (overrides the format inferred from the output path)",
    )
    parser.add_argument(
        "-q",
        "--quality",
        type=int,
        default=95,
        choices=range(1, 101),
        metavar="1-100",
        help="Quality for JPEG, WEBP, and HEIC output (default: 95)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate the arguments and print the output path without writing a file",
    )
    args = parser.parse_args(argv)

    try:
        result = convert_image(
            args.input,
            output=args.output,
            fmt=args.format,
            quality=args.quality,
            dry_run=args.dry_run,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        parser.exit(status=1, message=f"Error: {exc}\n")

    if args.dry_run:
        print(f"Would convert {args.input} -> {result}")
    else:
        print(f"Conversion complete! File saved as {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
