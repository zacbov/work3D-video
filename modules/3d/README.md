# Module 3D — Meshy ou Tripo

Ce module prépare les demandes de génération 3D via Meshy MCP ou Tripo API.

## Meshy MCP

```bash
python scripts/workspace.py request 3d --prompt "une chaise en bois"
python scripts/workspace.py validate assets/model.glb
```

La génération reste interactive : confirmation dans le chat et connexion navigateur à Meshy lorsque cela est demandé.

## Tripo API

Définis `TRIPO_API_KEY` dans ton environnement, sans la committer :

```bash
python scripts/tripo.py balance
python scripts/tripo.py generate --prompt "une chaise en bois"
python scripts/workspace.py validate assets/<task_id>.glb
```

Le prompt détaillé est dans `prompts/3d.md`.
