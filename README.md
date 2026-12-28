# work3D-video

Workspace interactif pour générer des modèles 3D avec Meshy et des vidéos ou images avec ZSky.

## Modules

- `modules/3d` : génération 3D via Meshy MCP.
- `modules/video` : vidéos et images via ZSky MCP.

## Utilisation

1. Connecter un agent compatible MCP avec accès navigateur.
2. Décrire la demande dans le chat.
3. Confirmer la génération et se connecter à Meshy ou ZSky si demandé.
4. Télécharger le résultat dans `assets/`.

## Limites du gratuit

- Meshy : connexion navigateur interactive, crédits et téléchargements limités.
- ZSky : vidéos HD de 5 secondes, une tâche à la fois, file d’attente partagée.
- Les générations ne doivent pas être lancées sans interaction dans GitHub Actions avec ces comptes gratuits.

## Configuration

Voir `config/mcp.example.json`.
