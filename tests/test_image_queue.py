import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from scripts import image_queue


class ImageQueueTests(unittest.TestCase):
    def test_list_pending_images(self):
        with tempfile.TemporaryDirectory() as directory:
            inbox = Path(directory) / "inbox"
            done = Path(directory) / "done"
            inbox.mkdir()
            done.mkdir()
            (inbox / "b.jpg").write_bytes(b"b")
            (inbox / "a.PNG").write_bytes(b"a")
            (inbox / "ignore.txt").write_bytes(b"text")
            (inbox / "done.jpg").write_bytes(b"done")
            (done / "done.jpg").write_bytes(b"done")
            pending = image_queue.list_pending_images(inbox, done)
            self.assertEqual([path.name for path in pending], ["a.PNG", "b.jpg"])

    def test_get_remaining_quota(self):
        response = MagicMock()
        response.read.return_value = b'{"base": 300, "current": 120, "resetsAt": null}'
        response.__enter__.return_value = response
        with patch("scripts.image_queue.urllib.request.urlopen", return_value=response) as urlopen:
            remaining = image_queue.get_remaining_quota("fake-token")
        self.assertEqual(remaining, 120)
        request = urlopen.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer fake-token")

    def test_process_queue_generates_until_quota_exhausted(self):
        with tempfile.TemporaryDirectory() as directory:
            inbox = Path(directory) / "inbox"
            done = Path(directory) / "done"
            assets = Path(directory) / "assets"
            inbox.mkdir()
            for name in ("a.jpg", "b.jpg", "c.jpg"):
                (inbox / name).write_bytes(name.encode())

            def fake_generate(client, image, output_dir):
                output = Path(output_dir) / f"{image.stem}.ply"
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(b"ply")
                return str(output)

            with patch("scripts.image_queue.get_remaining_quota", return_value=120), patch(
                "scripts.image_queue.create_client", return_value=MagicMock()
            ), patch("scripts.image_queue.generate_splat", side_effect=fake_generate) as generate:
                processed = image_queue.process_queue(inbox, done, assets, "token", required_seconds=60)
            self.assertEqual(processed, 2)
            self.assertEqual(generate.call_count, 2)
            self.assertTrue((done / "a.jpg").exists())
            self.assertTrue((done / "b.jpg").exists())
            self.assertTrue((inbox / "c.jpg").exists())
            self.assertTrue((assets / "a.ply").exists())
            self.assertTrue((assets / "b.ply").exists())

    def test_process_queue_skips_when_quota_insufficient(self):
        with tempfile.TemporaryDirectory() as directory:
            inbox = Path(directory) / "inbox"
            done = Path(directory) / "done"
            assets = Path(directory) / "assets"
            inbox.mkdir()
            (inbox / "a.jpg").write_bytes(b"a")
            with patch("scripts.image_queue.get_remaining_quota", return_value=30), patch(
                "scripts.image_queue.create_client"
            ) as create_client, patch("scripts.image_queue.generate_splat") as generate:
                processed = image_queue.process_queue(inbox, done, assets, "token", required_seconds=60)
            self.assertEqual(processed, 0)
            create_client.assert_not_called()
            generate.assert_not_called()
            self.assertTrue((inbox / "a.jpg").exists())


if __name__ == "__main__":
    unittest.main()
