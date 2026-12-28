import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path
from urllib import error, request

BASE_URL = "https://openapi.tripo3d.ai/v3"
DEFAULT_MODEL = "v3.5-20261108"


class TripoError(Exception):
    pass


def api_key():
    key = os.environ.get("TRIPO_API_KEY", "").strip()
    if not key:
        raise TripoError("TRIPO_API_KEY est requis.")
    return key


def api_request(method, path, key, payload=None, timeout=30):
    url = f"{BASE_URL}{path}"
    data = None
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = request.Request(url, data=data, headers=headers, method=method)
    try:
        with request.urlopen(req, timeout=timeout) as response:
            body = response.read()
    except error.HTTPError as exc:
        body = exc.read()
        try:
            details = json.loads(body)
        except json.JSONDecodeError:
            details = {"message": str(exc)}
        raise TripoError(details.get("message", str(exc))) from exc
    except error.URLError as exc:
        raise TripoError(f"Erreur réseau Tripo : {exc.reason}") from exc
    try:
        result = json.loads(body)
    except json.JSONDecodeError as exc:
        raise TripoError("Réponse Tripo invalide.") from exc
    if result.get("code") != 0:
        message = result.get("message", "Erreur Tripo")
        suggestion = result.get("suggestion")
        if suggestion:
            message = f"{message} — {suggestion}"
        raise TripoError(message)
    return result.get("data")


def get_balance(key):
    return api_request("GET", "/account/balance", key)


def create_text_to_model(key, prompt, model=DEFAULT_MODEL):
    prompt = prompt.strip()
    if not prompt:
        raise TripoError("Le prompt est obligatoire.")
    if len(prompt) > 1024:
        raise TripoError("Le prompt Tripo est limité à 1024 caractères.")
    data = api_request("POST", "/generation/text-to-model", key, {"prompt": prompt, "model": model})
    task_id = (data or {}).get("task_id")
    if not task_id:
        raise TripoError("task_id absent de la réponse Tripo.")
    return task_id


def get_task(key, task_id):
    return api_request("GET", f"/tasks/{task_id}", key)


def wait_for_task(key, task_id, interval=2, timeout=300):
    deadline = time.monotonic() + timeout
    while True:
        task = get_task(key, task_id)
        if task.get("files_expired") is True:
            raise TripoError("Les fichiers Tripo ont expiré.")
        status = task.get("status")
        if status == "success":
            return task
        if status in {"failed", "cancelled", "banned", "expired"}:
            detail = task.get("error_message") or task.get("message") or "aucun détail"
            raise TripoError(f"Tâche Tripo {status} : {detail}")
        if time.monotonic() >= deadline:
            raise TripoError(f"Délai Tripo dépassé pour la tâche {task_id}.")
        time.sleep(min(interval, max(0, deadline - time.monotonic())))


def download_model(task, output_dir="assets"):
    if task.get("files_expired") is True:
        raise TripoError("Les fichiers Tripo ont expiré.")
    model_url = (task.get("output") or {}).get("model_url")
    if not model_url:
        raise TripoError("model_url absent de la réponse Tripo.")
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    task_id = Path(str(task.get("task_id", "tripo-model"))).name
    destination = directory / f"{task_id}.glb"
    try:
        with request.urlopen(model_url, timeout=60) as response, destination.open("wb") as handle:
            shutil.copyfileobj(response, handle)
    except (error.URLError, OSError) as exc:
        raise TripoError(f"Téléchargement Tripo impossible : {exc}") from exc
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tripo")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("balance")
    generate_parser = subparsers.add_parser("generate")
    generate_parser.add_argument("--prompt", required=True)
    generate_parser.add_argument("--model", default=DEFAULT_MODEL)
    generate_parser.add_argument("--timeout", type=int, default=300)
    generate_parser.add_argument("--output-dir", default="assets")
    args = parser.parse_args(argv)
    try:
        key = api_key()
        if args.command == "balance":
            result = get_balance(key)
        else:
            task_id = create_text_to_model(key, args.prompt, args.model)
            task = wait_for_task(key, task_id, timeout=args.timeout)
            destination = download_model(task, args.output_dir)
            result = {"task_id": task_id, "status": task.get("status"), "file": str(destination)}
        sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    except (TripoError, OSError) as exc:
        sys.stderr.write(f"Erreur : {exc}\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
