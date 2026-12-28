import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts.workspace import build_request, main, validate_file


class WorkspaceTests(unittest.TestCase):
    def test_build_request_3d(self):
        request = build_request("3d", "  une chaise en bois  ")
        self.assertEqual(request["service"], "meshy")
        self.assertEqual(request["prompt"], "une chaise en bois")
        self.assertTrue(request["interactive"])

    def test_build_request_video(self):
        request = build_request("video", "une vague", duration=5)
        self.assertEqual(request["service"], "zsky")
        self.assertEqual(request["kind"], "video")
        self.assertEqual(request["duration_seconds"], 5)

    def test_build_request_image(self):
        request = build_request("video", "un robot", kind="image")
        self.assertEqual(request["kind"], "image")
        self.assertIsNone(request["duration_seconds"])

    def test_empty_prompt_is_rejected(self):
        with self.assertRaises(ValueError):
            build_request("3d", "   ")

    def test_long_video_is_rejected(self):
        with self.assertRaises(ValueError):
            build_request("video", "une vague", duration=6)

    def test_validate_glb(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "model.glb"
            file.write_bytes(b"glTF" + b"\x00" * 8)
            result = validate_file(file)
            self.assertEqual(result["module"], "3d")
            self.assertTrue(result["valid"])

    def test_invalid_glb_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "model.glb"
            file.write_bytes(b"not-a-glb")
            with self.assertRaises(ValueError):
                validate_file(file)

    def test_validate_mp4(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "clip.mp4"
            file.write_bytes(b"\x00\x00\x00\x18ftypisom" + b"\x00" * 8)
            result = validate_file(file)
            self.assertEqual(result["module"], "video")

    def test_validate_png(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "image.png"
            file.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 8)
            result = validate_file(file)
            self.assertEqual(result["module"], "image")

    def test_missing_file_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_file("missing.glb")

    def test_cli_request(self):
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main(["request", "3d", "--prompt", "une chaise"])
        self.assertEqual(exit_code, 0)
        request = json.loads(output.getvalue())
        self.assertEqual(request["module"], "3d")


if __name__ == "__main__":
    unittest.main()
