import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from scripts import test_trellis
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

    def test_image_to_gaussian_preprocesses_image(self):
        client = MagicMock()
        client.predict.side_effect = [
            "processed-image",
            ("state", "video", "glb", "glb"),
            ("gaussian", "gaussian"),
        ]
        with patch("scripts.test_trellis.get_client", return_value=client), patch("scripts.test_trellis.image_input", return_value="input-image"), patch("scripts.test_trellis.save_result_files", side_effect=lambda result: [str(result)]):
            test_trellis.run_mode("image-to-gaussian", "", "https://example.com/image.jpg", "token")
        self.assertEqual(client.predict.call_count, 3)
        self.assertEqual(client.predict.call_args_list[0].kwargs["api_name"], "/preprocess_image")
        self.assertEqual(client.predict.call_args_list[1].args[0], "processed-image")
        self.assertEqual(client.predict.call_args_list[2].kwargs["api_name"], "/extract_gaussian")


if __name__ == "__main__":
    unittest.main()
