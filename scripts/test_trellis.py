import argparse
import json
import os
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

TEXT_SPACE = "suvadityamuk/trellis-text-to-3d"
IMAGE_SPACE = "trellis-community/TRELLIS"
GAUSSIAN_SPACE = "VAST-AI/TripoSplat"


def text_parameters(prompt):
    return [prompt, 0, 7.5, 12, 7.5, 12, 0.95, 512]


def download_image(image_url):
    request = urllib.request.Request(
        image_url,
        headers={"User-Agent": "work3D-video/1.0 (https://github.com/zacbov/work3D-video)"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        content = response.read()
    suffix = Path(urlparse(image_url).path).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as handle:
        handle.write(content)
        return handle.name


def image_input(image_url):
    from gradio_client import handle_file
    if urlparse(image_url).scheme in {"http", "https"}:
        image_url = download_image(image_url)
    return handle_file(image_url)


def image_parameters(image):
    return [image, [], 0, 7.5, 12, 3.0, 12, "stochastic", 0.95, 1024]


def gaussian_parameters(image):
    return [image, 42, 20, 3.0, 262144, "ply"]


def get_client(repo_id, token):
    from gradio_client import Client
    return Client(repo_id, token=token)


def save_result_files(result, output_dir="assets"):
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    items = result if isinstance(result, (list, tuple)) else [result]
    saved = []
    for item in items:
        if isinstance(item, dict):
            source = item.get("url") or item.get("path")
            original_name = item.get("orig_name")
        else:
            source = item
            original_name = None
        if not source:
            continue
        source = str(source)
        name = Path(original_name or Path(urlparse(source).path).name or "output").name
        destination = directory / name
        try:
            if Path(source).is_file():
                shutil.copyfile(source, destination)
            else:
                with urllib.request.urlopen(source, timeout=60) as response, destination.open("wb") as handle:
                    shutil.copyfileobj(response, handle)
            saved.append(str(destination))
        except Exception:
            continue
    return saved


def run_mode(mode, prompt, image_url, token):
    if mode == "text-to-3d":
        client = get_client(TEXT_SPACE, token)
        result = client.predict(*text_parameters(prompt), api_name="/generate_and_extract_glb")
        return {"mode": mode, "files": save_result_files(result)}
    if mode == "image-to-3d":
        client = get_client(IMAGE_SPACE, token)
        processed = client.predict(image_input(image_url), api_name="/preprocess_image")
        result = client.predict(*image_parameters(processed), api_name="/generate_and_extract_glb")
        return {"mode": mode, "files": save_result_files(result)}
    if mode == "image-to-gaussian":
        client = get_client(GAUSSIAN_SPACE, token)
        result = client.predict(*gaussian_parameters(image_input(image_url)), api_name="/generate")
        return {"mode": mode, "files": save_result_files(result)}
    raise ValueError(f"Mode inconnu : {mode}")


def redact(message, token):
    return message.replace(token, "[REDACTED]")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["text-to-3d", "image-to-3d", "image-to-gaussian"], required=True)
    parser.add_argument("--prompt", default="a wooden chair")
    parser.add_argument("--image-url", default="")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args(argv)
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        sys.stderr.write("Erreur : HF_TOKEN est requis.\n")
        return 1
    try:
        if args.verify_only:
            repo = TEXT_SPACE if args.mode == "text-to-3d" else IMAGE_SPACE
            client = get_client(repo, token)
            client.view_api()
            result = {"mode": args.mode, "api_verified": repo}
        else:
            if args.mode != "text-to-3d" and not args.image_url:
                raise ValueError("--image-url est requis pour les modes image.")
            result = run_mode(args.mode, args.prompt, args.image_url, token)
    except Exception as exc:
        sys.stderr.write(f"Erreur : {redact(str(exc), token)}\n")
        return 1
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
