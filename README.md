# work3D-video

Workspace interactif pour générer des modèles 3D avec Meshy et des vidéos ou images avec ZSky.

## Modules

- `modules/3d` et `prompts/3d.md` : génération 3D via Meshy MCP.
- `modules/video` et `prompts/video.md` : vidéos et images via ZSky MCP.

## Utilisation

1. Connecter un agent compatible MCP avec accès navigateur.
2. Décrire la demande dans le chat.
3. Confirmer la génération et se connecter à Meshy ou ZSky si demandé.
4. Télécharger le résultat dans `assets/`.

### Préparer une demande

```bash
python scripts/workspace.py request 3d --prompt "une chaise en bois"
python scripts/workspace.py request video --prompt "une vague" --kind video --duration 5
python scripts/workspace.py request video --prompt "un robot" --kind image
```

### Valider un fichier généré

```bash
python scripts/workspace.py validate assets/model.glb
```

### Tests

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests
```

## Test TRELLIS dans GitHub Actions

Le workflow `Test TRELLIS` peut être lancé manuellement depuis l’onglet **Actions**. Le mode `image-to-gaussian` utilise `VAST-AI/TripoSplat`.

- `mode` : `text-to-3d`, `image-to-3d` ou `image-to-gaussian`.
- `run_generation` : laisser `false` pour vérifier uniquement les endpoints, ou `true` pour générer et consommer le quota ZeroGPU.
- `prompt` : prompt utilisé pour `text-to-3d`.
- `image_url` : URL publique de l’image pour `image-to-3d` et `image-to-gaussian`.

Le secret `HF_TOKEN` du repo est utilisé uniquement dans GitHub Actions. Les fichiers générés sont enregistrés dans `assets/` et commités sur la branche de test (pas sur `main`), puis publiés en artifact. L’image originale est conservée sous son nom d’origine ; le `preprocessed.png` redimensionné de TripoSplat n’est pas enregistré.

## File d’attente des images

Dépose des images `.jpg`, `.jpeg`, `.png` ou `.webp` dans `images/inbox/` via GitHub, avec de préférence des noms de fichiers uniques.
Le workflow `Image queue` s’exécute toutes les heures et peut aussi être lancé manuellement. Il :
- vérifie le quota ZeroGPU avec `HF_TOKEN` ;
- génère un splat TripoSplat pour chaque image en attente tant que le quota permet ;
- déplace les images terminées dans `images/done/` et écrit `assets/<nom>.ply` ;
- pousse les changements sur une branche `automation/image-queue-...`, ouvre une PR et la merge automatiquement sur `main`.

Si une PR d’automatisation est déjà ouverte, le workflow attend sa fusion. Le merge est direct et ne supprime pas la branche ; une branche protégée avec reviews ou checks requis peut nécessiter une intervention manuelle. En cas d’erreur, l’image reste dans `images/inbox/`.
Le contrôle porte sur le quota ZeroGPU inclus ; il ne détecte pas un solde de crédits payants.

## Limites du gratuit

- Meshy : connexion navigateur interactive, crédits et téléchargements limités.
- ZSky : vidéos HD de 5 secondes, une tâche à la fois, file d’attente partagée.
- Les générations ne doivent pas être lancées sans interaction dans GitHub Actions avec ces comptes gratuits.

## Configuration

Voir `config/mcp.example.json` et adapter la configuration à ton client MCP.
