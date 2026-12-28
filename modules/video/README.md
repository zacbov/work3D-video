# Module vidéo et images — ZSky

Ce module prépare les demandes de génération vidéo et image et guide l’agent compatible MCP vers ZSky.

```bash
python scripts/workspace.py request video --prompt "une vague" --kind video --duration 5
python scripts/workspace.py request video --prompt "un robot" --kind image
python scripts/workspace.py validate assets/clip.mp4
```

La génération reste interactive : confirmation dans le chat et connexion navigateur à ZSky lorsque cela est demandé. Le prompt détaillé est dans `prompts/video.md`.
