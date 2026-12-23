# Photo Converter

A small command-line tool to convert images between **HEIC/HEIF** and common
formats (**JPG, PNG, WEBP**) using [Pillow](https://python-pillow.org/) and
[`pillow-heif`](https://github.com/bigcat88/pillow_heif).

It started as a one-off script that turned a JPG into HEIC; this version keeps
that workflow and adds HEIC → JPG/PNG/WEBP conversion, explicit output paths,
and a quality option.

## Features

- Convert **JPG / PNG / WEBP → HEIC** (the original workflow).
- Convert **HEIC/HEIF → JPG / PNG / WEBP**.
- Convert between any pair of supported formats.
- Output name derived automatically when omitted.
- Quality control for JPEG, WEBP, and HEIC output.
- Clear error messages for missing files or unsupported extensions.

## Installation

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

> `pillow-heif` ships prebuilt wheels with `libheif` for Windows, macOS, and
> Linux, so no system packages are normally needed.

## Usage

```bash
# JPG -> HEIC (default when the input is JPG/PNG/WEBP)
python PHOTO.py photo.jpg                  # creates photo.heic next to it

# Explicit output path
python PHOTO.py photo.jpg converted.heic

# HEIC -> JPG (default when the input is HEIC)
python PHOTO.py photo.heic                 # creates photo.jpg next to it

# Choose the format explicitly
python PHOTO.py photo.heic --format png    # creates photo.png
python PHOTO.py photo.png --format webp

# Quality for JPEG / WEBP / HEIC (1-100, default 95)
python PHOTO.py photo.jpg --quality 90

# Show the tool version
python PHOTO.py --version

# Validate arguments and show the output path without writing any file
python PHOTO.py photo.jpg --dry-run
```

If input and output would have the same name (for example `photo.jpg` →
`photo.jpg`), the tool stops and asks for a different output path instead of
overwriting the original.

## Project structure

```
Photo-Converter/
├── PHOTO.py           # CLI converter
├── requirements.txt   # Pillow + pillow-heif
├── tests/
│   └── test_photo.py  # unit tests with synthetic images
├── .github/workflows/
│   └── tests.yml      # CI test workflow
├── .gitignore
└── README.md
```

## How it works

1. `register_heif_opener()` adds HEIC/HEIF support to Pillow.
2. `Image.open(source)` reads the input; RGBA/palette images are converted to
   RGB before JPEG encoding.
3. `img.save(output, format=..., quality=...)` writes the target format, with
   quality applied only to lossy formats (JPEG, WEBP, HEIC).

## Testing

```bash
python -m unittest discover -s tests -v
```

The tests create synthetic images in a temporary directory; they never touch
your personal photos. CI runs the same command on every push and pull request.

## Notes

- HEIC output uses Pillow format `"HEIF"` (the HEIF container is what `.heic`
  files use).
- The repository does not include sample photos; test with your own images.
