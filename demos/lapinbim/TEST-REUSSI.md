# Test de connexion MCP LapinBIM — RÉUSSI ✅

Date : 23 décembre 2026

## Chaîne fonctionnelle validée

```
Prompt → OpenCode v2.6.7 → Ollama local (DeepSeek V4.1 Flash)
       → bridge MCP (lapin-mcp.mjs) → LapinBIM desktop → modèle IFC modifié
```

**21 outils MCP exposés**, lecture et modification du modèle en direct,
**100 % local** (aucune limite de quota cloud).

## Configuration exacte (Windows)

| Composant | Version / chemin |
|-----------|------------------|
| Node.js | v26.15.1 (winget `OpenJS.NodeJS.LTS`) |
| LapinBIM desktop | bridge MCP : `D:\Users\gille\AppData\Local\Lapin\resources\lapin-mcp.mjs` |
| OpenCode CLI | v2.6.7 (`npm i -g @opencode/cli@latest`) |
| Config OpenCode | `C:\Users\gille\.config\opencode\opencode.json` |
| Modèle local | DeepSeek V4.1 Flash via Ollama (aussi qwen3-coder:30b disponible) |
| Ollama context | `OLLAMA_CONTEXT_LENGTH=16384` |

Commandes clés :

```powershell
# Installer OpenCode (postinstall bloqué par défaut avec npm allowScripts)
npm i -g @opencode/cli@latest
npm config set allow-scripts=@opencode/cli --location=user
npm i -g @opencode/cli@latest

# Connecter le bridge Lapin (ATTENTION : ne pas passer --profile à opencode mcp add,
# OpenCode v2 le parse comme son propre flag même après --)
opencode mcp add lapin --global -- node "D:\Users\gille\AppData\Local\Lapin\resources\lapin-mcp.mjs"
opencode mcp list
```

## Pièges rencontrés et contournements

1. **Node.js 22+ requis** uniquement pour le bridge MCP (`lapin-mcp.mjs`), pas pour LapinBIM lui-même.
2. **Gemini CLI** : l'authentification « Sign in with Google » individuelle n'est plus supportée
   → passer par une **clé API** Google AI Studio (`/auth` → Use Gemini API Key).
3. **Gemini CLI free tier** : limite de **5 requêtes/minute** — espacer les requêtes d'1 minute.
4. **Nom de fichier de config Gemini** : le loader Node.js attend `settings.json` **en minuscules** ;
   `Setting.json.py` puis `Setting.json` (S majuscule) ne sont pas chargés. Renommer en minuscules exactes.
5. **OpenCode npm** : le `postinstall` (sélection du binaire natif) est bloqué par la politique
   `allowScripts` → `npm config set allow-scripts=@opencode/cli --location=user` puis réinstaller.
6. **OpenCode v2 `mcp add`** : le flag `--profile` est parsé comme flag OpenCode même après `--`
   (`Unrecognized flag: --profile`) → ajouter le serveur **sans** `--profile` (full profile),
   ou éditer `opencode.json` manuellement pour ajouter `"--profile", "small"` à la commande.
7. **npm depuis `system32` ou un dossier sans `package.json`** → erreur `ENOENT package.json` ;
   lancer les commandes npm depuis le dossier utilisateur.

## Démonstration : ajout d'un mur par prompt

Prompt donné à OpenCode :

> Add a wall of 8 metres on the ground floor

Résultat dans LapinBIM (via `lapin_execute`) :

- Mur **« Wall 200 »** sur Ground floor, ID `2G55ToSkT0dOxno9KYPi0w`
- De (0, 0) à (8, 0) → **8,00 m** de long
- Hauteur 3,00 m (hauteur d'étage), épaisseur 0,20 m, **volume 4,8 m³**
- Type de mur **« Wall 200 » créé automatiquement** (couche de brique 20 cm)
- Chaque modification = **1 pas d'annulation** (réversible avec Ctrl+Z)

Projet avant : 3 étages (Foundations −1,50 m / Ground floor 0,00 m / First floor 3,00 m), 0 élément.
Projet après : 1 élément (le mur).

## Performances (local Ollama)

| Opération | Temps | Débit |
|-----------|-------|-------|
| Lecture du projet (`lapin_overview`) | 3,2 s | 251,7 tok/s |
| Ajout d'un mur (`lapin_execute`) | 20,1 s | 294,3 tok/s |

## Outils MCP exposés (21)

- **Découverte** : `lapin_info`, `lapin_find`, `lapin_describe`, `lapin_related`
- **Lecture** : `lapin_overview`, `lapin_model`, `lapin_elements`, `lapin_aggregate`,
  `lapin_quantities`, `lapin_neighbors`, `lapin_path`, `lapin_pick`, `lapin_query`
- **Modification** : `lapin_execute`, `lapin_undo`, `lapin_redo`, `lapin_save`
- **Documents** : `lapin_documents`, `lapin_document_export`, `lapin_export_jg`

## Références

- Guide LapinBIM MCP : [README.md](README.md) dans ce dossier
- Doc officielle : <https://github.com/Ciuntuc-BIM-Studio/lapin/blob/main/docs/user/mcp.md>
- OpenCode MCP : <https://opencode.ai/docs/mcp-servers>
