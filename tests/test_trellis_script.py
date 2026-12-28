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
        with patch("scripts.test_trellis.get_client", return_value=client) as get_client, patch("scripts.test_trellis.prepare_image", return_value="assets/image.jpg"), patch("scripts.test_trellis.image_input", return_value="input-image"), patch("scripts.test_trellis.save_result_files", side_effect=lambda result, **kwargs: [str(result)]) as save_files:
            test_trellis.run_mode("image-to-gaussian", "", "https://example.com/image.jpg", "token")
        get_client.assert_called_once_with("VAST-AI/TripoSplat", "token")
        client.predict.assert_called_once()
        args = client.predict.call_args
        self.assertEqual(args.kwargs["api_name"], "/generate")
        self.assertEqual(args.args[0], "input-image")
        self.assertEqual(args.args[1:], (42, 20, 3.0, 262144, "ply"))
        self.assertEqual(save_files.call_args.kwargs["exclude"], {"preprocessed.png"})

    def test_save_result_files_skips_excluded_and_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "splat.ply"
            source.write_bytes(b"ply")
            preprocessed = Path(directory) / "preprocessed.png"
            preprocessed.write_bytes(b"png")
            output = Path(directory) / "assets"
            saved = save_result_files(
                [str(source), str(source), str(preprocessed)],
                output,
                exclude={"preprocessed.png"},
            )
            self.assertEqual(saved, [str(output / "splat.ply")])

    def test_prepare_image_copies_local_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.jpg"
            source.write_bytes(b"original")
            output = Path(directory) / "assets"
            prepared = test_trellis.prepare_image(str(source), str(output))
            self.assertEqual(Path(prepared), output / "input.jpg")
            self.assertEqual((output / "input.jpg").read_bytes(), b"original")

    def test_download_image_uses_user_agent(self):
        response = MagicMock()
        response.read.return_value = b"image"
        response.__enter__.return_value = response
        with patch("scripts.test_trellis.urllib.request.urlopen", return_value=response) as urlopen:
            path = test_trellis.download_image("https://example.com/image.jpg")
        self.addCleanup(Path(path).unlink, missing_ok=True)
        self.assertEqual(Path(path).read_bytes(), b"image")
        request = urlopen.call_args.args[0]
        self.assertEqual(
            request.get_header("User-agent"),
            "work3D-video/1.0 (https://github.com/zacbov/work3D-video)",
        )
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 60)


if __name__ == "__main__":
    unittest.main()
