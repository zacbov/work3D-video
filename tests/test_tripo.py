import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import tripo


class JsonResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class TripoTests(unittest.TestCase):
    def test_api_key_required(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(tripo.TripoError):
                tripo.api_key()

    def test_api_request_success(self):
        response = JsonResponse({"code": 0, "data": {"balance": 100}})
        with patch("scripts.tripo.request.urlopen", return_value=response):
            data = tripo.api_request("GET", "/account/balance", "key")
        self.assertEqual(data, {"balance": 100})

    def test_api_error(self):
        response = JsonResponse({"code": 2010, "message": "Insufficient balance", "suggestion": "Top up"})
        with patch("scripts.tripo.request.urlopen", return_value=response):
            with self.assertRaises(tripo.TripoError) as context:
                tripo.api_request("GET", "/account/balance", "key")
        self.assertIn("Insufficient balance", str(context.exception))

    def test_create_text_to_model(self):
        with patch("scripts.tripo.api_request", return_value={"task_id": "abc"}) as api:
            task_id = tripo.create_text_to_model("key", "  une chaise  ")
        self.assertEqual(task_id, "abc")
        api.assert_called_once_with(
            "POST",
            "/generation/text-to-model",
            "key",
            {"prompt": "une chaise", "model": tripo.DEFAULT_MODEL},
        )

    def test_wait_for_task_success(self):
        tasks = [
            {"status": "running"},
            {"status": "success", "output": {"model_url": "https://example.com/model.glb"}},
        ]
        with patch("scripts.tripo.get_task", side_effect=tasks), patch("scripts.tripo.time.sleep"):
            task = tripo.wait_for_task("key", "abc", interval=0, timeout=10)
        self.assertEqual(task["status"], "success")

    def test_wait_for_task_failed(self):
        with patch("scripts.tripo.get_task", return_value={"status": "failed", "error_message": "bad"}):
            with self.assertRaises(tripo.TripoError):
                tripo.wait_for_task("key", "abc", interval=0, timeout=10)

    def test_expired_task_is_rejected(self):
        with patch("scripts.tripo.get_task", return_value={"status": "success", "files_expired": True}):
            with self.assertRaises(tripo.TripoError):
                tripo.wait_for_task("key", "abc", interval=0, timeout=10)

    def test_download_model(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch("scripts.tripo.request.urlopen", return_value=io.BytesIO(b"glTF-data")):
                destination = tripo.download_model(
                    {"task_id": "abc", "output": {"model_url": "https://example.com/model.glb"}},
                    directory,
                )
            self.assertEqual(destination.name, "abc.glb")
            self.assertEqual(destination.read_bytes(), b"glTF-data")


if __name__ == "__main__":
    unittest.main()
