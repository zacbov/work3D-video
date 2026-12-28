# work3D-video

Workspace interactif et API pour générer des modèles 3D avec Meshy ou Tripo, et des vidéos ou images avec ZSky.

## Modules

- `modules/3d` et `prompts/3d.md` : génération 3D via Meshy MCP ou Tripo API.
- `modules/video` et `prompts/video.md` : vidéos et images via ZSky MCP.

## Utilisation

1. Connecter un agent compatible MCP avec accès navigateur pour Meshy ou ZSky.
2. Décrire la demande dans le chat.
3. Confirmer la génération et se connecter aux services si demandé.
4. Télécharger le résultat dans `assets/`.

### Préparer une demande

```bash
python scripts/workspace.py request 3d --prompt "une chaise en bois"
python scripts/workspace.py request video --prompt "une vague" --kind video --duration 5
python scripts/workspace.py request video --prompt "un robot" --kind image
```

### Tripo API

Définis `TRIPO_API_KEY` dans ton environnement, puis :

```bash
python scripts/tripo.py balance
python scripts/tripo.py generate --prompt "une chaise en bois"
```

### Valider un fichier généré

```bash
python scripts/workspace.py validate assets/model.glb
```

### Tests

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests
```

## Limites

- Meshy : connexion navigateur interactive, crédits et téléchargements limités.
- ZSky : vidéos HD de 5 secondes, une tâche à la fois, file d’attente partagée.
- Tripo API : crédits payants, fichiers générés conservés 7 jours sur les serveurs Tripo.
- Les générations Meshy et ZSky ne doivent pas être lancées sans interaction dans GitHub Actions avec ces comptes gratuits.

## Configuration

Voir `config/mcp.example.json` et adapter la configuration à ton client MCP.
