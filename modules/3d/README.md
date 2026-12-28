# Module 3D — Meshy

Ce module prépare les demandes de génération 3D et guide l’agent compatible MCP vers Meshy.

```bash
python scripts/workspace.py request 3d --prompt "une chaise en bois"
python scripts/workspace.py validate assets/model.glb
```

La génération reste interactive : confirmation dans le chat et connexion navigateur à Meshy lorsque cela est demandé. Le prompt détaillé est dans `prompts/3d.md`.
