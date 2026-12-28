# Prompt vidéo et image

Utilise le module vidéo et le serveur ZSky MCP.

1. Demande le prompt et le type : vidéo ou image.
2. Pour une vidéo gratuite, limite la durée à 5 secondes.
3. Prépare la requête avec `python scripts/workspace.py request video --prompt "..." --kind video --duration 5`.
4. Attends la confirmation de l’utilisateur et la connexion ZSky si nécessaire.
5. Génère avec ZSky MCP en respectant la file d’attente.
6. Télécharge le fichier dans `assets/` et valide-le avec `python scripts/workspace.py validate assets/<fichier>`.
