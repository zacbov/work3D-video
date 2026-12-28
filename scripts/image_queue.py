import argparse
import json
import os
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

try:
    from scripts.test_trellis import redact, save_result_files
except ModuleNotFoundError:
    from test_trellis import redact, save_result_files

GAUSSIAN_SPACE = "VAST-AI/TripoSplat"
QUOTA_URL = "https://huggingface.co/api/spaces/zero-gpu/quota"
REQUIRED_QUOTA_SECONDS = 60
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
USER_AGENT = "work3D-video/1.0 (https://github.com/zacbov/work3D-video)"


def list_pending_images(inbox, done):
    inbox_directory = Path(inbox)
    done_directory = Path(done)
    if not inbox_directory.exists():
        return []
    return sorted(
        [
            path
            for path in inbox_directory.iterdir()
            if path.is_file()
            and path.suffix.lower() in SUPPORTED_EXTENSIONS
            and not (done_directory / path.name).exists()
        ],
        key=lambda path: path.name.lower(),
    )


def get_remaining_quota(token):
    request = urllib.request.Request(
        QUOTA_URL,
        headers={"Authorization": f"Bearer {token}", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.load(response)
    return float(payload["current"])


def create_client(token):
    from gradio_client import Client
    return Client(GAUSSIAN_SPACE, token=token)


def generate_splat(client, image_path, output_dir):
    from gradio_client import handle_file
    result = client.predict(
        handle_file(str(image_path)),
        42,
        20,
        3.0,
        262144,
        "ply",
        api_name="/generate",
    )
    with tempfile.TemporaryDirectory() as directory:
        saved = save_result_files(result, output_dir=directory, exclude={"preprocessed.png"})
        if not saved:
            raise RuntimeError("Le Space n’a retourné aucun fichier PLY.")
        destination = Path(output_dir) / f"{Path(image_path).stem}.ply"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(saved[0], destination)
        return str(destination)


def process_queue(inbox, done, output_dir, token, required_seconds=REQUIRED_QUOTA_SECONDS):
    pending = list_pending_images(inbox, done)
    if not pending:
        print("Aucune image en attente.")
        return 0
    remaining = get_remaining_quota(token)
    print(f"Quota ZeroGPU restant : {remaining:.0f} s")
    if remaining < required_seconds:
        print(f"Quota insuffisant : {required_seconds:.0f} s requis.")
        return 0
    client = create_client(token)
    done_directory = Path(done)
    done_directory.mkdir(parents=True, exist_ok=True)
    processed = 0
    for image in pending:
        if remaining < required_seconds:
            print("Quota ZeroGPU insuffisant pour continuer.")
            break
        output = Path(output_dir) / f"{image.stem}.ply"
        if output.exists():
            shutil.move(str(image), str(done_directory / image.name))
            print(f"Déjà généré : {image.name}")
            continue
        try:
            generate_splat(client, image, output_dir)
            shutil.move(str(image), str(done_directory / image.name))
        except Exception as exc:
            print(f"Erreur pour {image.name} : {redact(str(exc), token)}", file=sys.stderr)
            break
        processed += 1
        remaining -= required_seconds
        print(f"Terminé : {image.name} -> {output}")
    print(f"{processed} image(s) générée(s). Quota estimé restant : {max(remaining, 0):.0f} s")
    return processed


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--inbox", default="images/inbox")
    parser.add_argument("--done", default="images/done")
    parser.add_argument("--output-dir", default="assets")
    args = parser.parse_args(argv)
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        sys.stderr.write("Erreur : HF_TOKEN est requis.\n")
        return 1
    try:
        process_queue(args.inbox, args.done, args.output_dir, token)
    except Exception as exc:
        sys.stderr.write(f"Erreur : {redact(str(exc), token)}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
