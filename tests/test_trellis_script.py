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

    def test_image_to_gaussian_uses_triposplat(self):
        client = MagicMock()
        client.predict.return_value = ("prepared", "ply", "download", "info")
        with patch("scripts.test_trellis.get_client", return_value=client) as get_client, patch("scripts.test_trellis.image_input", return_value="input-image"), patch("scripts.test_trellis.save_result_files", side_effect=lambda result: [str(result)]):
            test_trellis.run_mode("image-to-gaussian", "", "https://example.com/image.jpg", "token")
        get_client.assert_called_once_with("VAST-AI/TripoSplat", "token")
        client.predict.assert_called_once()
        args = client.predict.call_args
        self.assertEqual(args.kwargs["api_name"], "/generate")
        self.assertEqual(args.args[0], "input-image")
        self.assertEqual(args.args[1:], (42, 20, 3.0, 262144, "ply"))


if __name__ == "__main__":
    unittest.main()
