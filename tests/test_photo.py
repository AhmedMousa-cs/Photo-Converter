"""Tests for PHOTO.py using synthetic images (no personal photos)."""

from __future__ import annotations

import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from PIL import Image

from PHOTO import __version__, convert_image, main


class PhotoConverterTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.jpg = self.tmp / "sample.jpg"
        self.png = self.tmp / "sample.png"
        self.rgba = self.tmp / "alpha.png"
        Image.new("RGB", (32, 24), (30, 120, 200)).save(self.jpg, quality=95)
        Image.new("RGB", (32, 24), (200, 120, 30)).save(self.png)
        Image.new("RGBA", (16, 16), (200, 40, 40, 128)).save(self.rgba)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_jpg_to_heic_and_back(self) -> None:
        heic = self.tmp / "out.heic"
        convert_image(self.jpg, heic)
        self.assertTrue(heic.is_file())
        with Image.open(heic) as img:
            self.assertEqual(img.format, "HEIF")
            self.assertEqual(img.size, (32, 24))

        back = self.tmp / "back.jpg"
        convert_image(heic, back)
        with Image.open(back) as img:
            self.assertEqual(img.format, "JPEG")
            self.assertEqual(img.size, (32, 24))

    def test_png_to_webp_with_quality(self) -> None:
        webp = self.tmp / "out.webp"
        convert_image(self.png, webp, quality=80)
        with Image.open(webp) as img:
            self.assertEqual(img.format, "WEBP")

    def test_rgba_png_to_jpg_converts_to_rgb(self) -> None:
        out = self.tmp / "alpha.jpg"
        convert_image(self.rgba, out)
        with Image.open(out) as img:
            self.assertEqual(img.format, "JPEG")
            self.assertEqual(img.mode, "RGB")

    def test_explicit_format_overrides_output_extension(self) -> None:
        out = self.tmp / "custom.data"
        convert_image(self.png, out, fmt="webp")
        with Image.open(out) as img:
            self.assertEqual(img.format, "WEBP")

    def test_same_input_and_output_rejected(self) -> None:
        with self.assertRaises(ValueError):
            convert_image(self.jpg, self.jpg)

    def test_missing_input_file(self) -> None:
        with self.assertRaises(FileNotFoundError):
            convert_image(self.tmp / "missing.jpg")

    def test_unknown_output_extension(self) -> None:
        with self.assertRaises(ValueError):
            convert_image(self.jpg, self.tmp / "out.xyz")

    def test_unsupported_input_extension(self) -> None:
        txt = self.tmp / "note.txt"
        txt.write_text("not an image", encoding="utf-8")
        with self.assertRaises(ValueError):
            convert_image(txt)

    def test_version_flag(self) -> None:
        output = StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit) as exc:
            main(["--version"])
        self.assertEqual(exc.exception.code, 0)
        self.assertIn(__version__, output.getvalue())

    def test_dry_run_does_not_write_file(self) -> None:
        out = self.tmp / "dry.heic"
        returned = convert_image(self.jpg, out, dry_run=True)
        self.assertEqual(returned, out)
        self.assertFalse(out.exists())

    def test_cli_dry_run_prints_target_without_writing(self) -> None:
        out = self.tmp / "cli-dry.webp"
        output = StringIO()
        with redirect_stdout(output):
            rc = main([str(self.png), str(out), "--dry-run"])
        self.assertEqual(rc, 0)
        self.assertIn("Would convert", output.getvalue())
        self.assertIn(str(out), output.getvalue())
        self.assertFalse(out.exists())

    def test_cli_dry_run_missing_input_exits_with_error(self) -> None:
        err = StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as exc:
            main([str(self.tmp / "missing.jpg"), "--dry-run"])
        self.assertEqual(exc.exception.code, 1)
        self.assertIn("Input file not found", err.getvalue())


if __name__ == "__main__":
    unittest.main()
