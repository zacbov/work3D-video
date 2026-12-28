import tempfile
import unittest
from pathlib import Path

from scripts.test_trellis import save_result_files, text_parameters


class TrellisScriptTests(unittest.TestCase):
    def test_text_parameters(self):
        self.assertEqual(
            text_parameters("une chaise"),
            ["une chaise", 0, 7.5, 12, 7.5, 12, 0.95, 512],
        )

    def test_save_result_files(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "model.glb"
            source.write_bytes(b"glTF-data")
            output = Path(directory) / "assets"
            saved = save_result_files([str(source)], output)
            self.assertEqual(saved, [str(output / "model.glb")])
            self.assertEqual((output / "model.glb").read_bytes(), b"glTF-data")


if __name__ == "__main__":
    unittest.main()
