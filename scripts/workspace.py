import argparse
import json
import sys
from pathlib import Path

FORMATS = {
    "3d": {".glb", ".gltf", ".obj", ".stl"},
    "video": {".mp4", ".webm"},
    "image": {".png", ".jpg", ".jpeg", ".webp"},
}


def validate_input(input_path):
    if not input_path:
        return None
    input_file = Path(input_path)
    if not input_file.is_file():
        raise ValueError(f"Fichier d’entrée introuvable : {input_file}")
    if input_file.suffix.lower() not in FORMATS["image"]:
        raise ValueError("L’image d’entrée doit être PNG, JPG ou WebP.")
    return str(input_file)


def build_request(module, prompt, kind="video", duration=5, input_path=None):
    prompt = prompt.strip()
    if not prompt:
        raise ValueError("Le prompt est obligatoire.")
    input_file = validate_input(input_path)
    if module == "3d":
        return {
            "module": "3d",
            "service": "meshy",
            "prompt": prompt,
            "input": input_file,
            "interactive": True,
            "output_directory": "assets",
        }
    if module == "video":
        if kind not in {"video", "image"}:
            raise ValueError("Le type doit être vidéo ou image.")
        if kind == "video" and not 1 <= duration <= 5:
            raise ValueError("La durée gratuite d’une vidéo ZSky est de 1 à 5 secondes.")
        return {
            "module": "video",
            "service": "zsky",
            "kind": kind,
            "prompt": prompt,
            "duration_seconds": duration if kind == "video" else None,
            "input": input_file,
            "interactive": True,
            "output_directory": "assets",
        }
    raise ValueError(f"Module inconnu : {module}")


def validate_file(path):
    file = Path(path)
    if not file.is_file():
        raise ValueError(f"Fichier introuvable : {file}")
    size = file.stat().st_size
    if size == 0:
        raise ValueError(f"Fichier vide : {file}")
    suffix = file.suffix.lower()
    module = next((name for name, extensions in FORMATS.items() if suffix in extensions), None)
    if module is None:
        raise ValueError(f"Format non pris en charge : {suffix or 'sans extension'}")
    with file.open("rb") as handle:
        header = handle.read(12)
    if suffix == ".glb" and header[:4] != b"glTF":
        raise ValueError("Le fichier GLB est invalide.")
    if suffix == ".mp4" and header[4:8] != b"ftyp":
        raise ValueError("Le fichier MP4 est invalide.")
    if suffix == ".webm" and header[:4] != b"\x1aE\xdf\xa3":
        raise ValueError("Le fichier WebM est invalide.")
    if suffix == ".png" and header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Le fichier PNG est invalide.")
    if suffix in {".jpg", ".jpeg"} and header[:3] != b"\xff\xd8\xff":
        raise ValueError("Le fichier JPEG est invalide.")
    if suffix == ".webp" and (header[:4] != b"RIFF" or header[8:12] != b"WEBP"):
        raise ValueError("Le fichier WebP est invalide.")
    return {"file": str(file), "module": module, "size_bytes": size, "valid": True}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="workspace")
    subparsers = parser.add_subparsers(dest="command", required=True)
    request_parser = subparsers.add_parser("request")
    request_parser.add_argument("module", choices=["3d", "video"])
    request_parser.add_argument("--prompt", required=True)
    request_parser.add_argument("--kind", choices=["video", "image"], default="video")
    request_parser.add_argument("--duration", type=int, default=5)
    request_parser.add_argument("--input")
    request_parser.add_argument("--output")
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("file")
    args = parser.parse_args(argv)
    try:
        if args.command == "request":
            request = build_request(args.module, args.prompt, args.kind, args.duration, args.input)
            content = json.dumps(request, ensure_ascii=False, indent=2) + "\n"
            if args.output:
                output = Path(args.output)
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(content, encoding="utf-8")
            else:
                sys.stdout.write(content)
        else:
            result = validate_file(args.file)
            sys.stdout.write(json.dumps(result, ensure_ascii=False) + "\n")
    except (ValueError, OSError) as error:
        sys.stderr.write(f"Erreur : {error}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
