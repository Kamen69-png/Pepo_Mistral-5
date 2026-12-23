# LapinBIM : pilotage par agent IA via MCP (Windows)

[LapinBIM](https://lapinbim.com) (Lapin) est un modéliseur BIM open source
(licence MIT) **natif IFC**, disponible en application desktop et en navigateur.
L'application desktop embarque un **bridge MCP** (`lapin-mcp.mjs`) qui permet à un
agent IA de travailler sur le projet Lapin ouvert : lire le modèle, ajouter ou
modifier des éléments, demander des quantités, sauvegarder. **Chaque modification
de l'agent est un pas d'annulation (undo) unique.**

> **Limite importante** : le bridge ne fonctionne qu'avec l'application **desktop
> ouverte sur votre propre machine**. L'engine écoute sur `127.0.0.1` ; rien n'est
> envoyé ailleurs par le script. La version navigateur de LapinBIM n'a pas de
> bridge MCP.

## 1. Installer Node.js 22 ou plus (Windows)

Node.js est nécessaire **uniquement pour le bridge MCP** (le script
`lapin-mcp.mjs`), pas pour LapinBIM lui-même.

Vérifier d'abord si Node est déjà présent et sa version :

```powershell
node --version
```

Si la commande est introuvable ou si la version est inférieure à `v22`, installer
Node.js LTS (22.x ou plus) :

**Option A — winget (recommandé)** :

```powershell
winget install OpenJS.NodeJS.LTS
```

**Option B — installateur** : télécharger le MSI **LTS** sur
<https://nodejs.org/fr/download/> et l'exécuter.

Vérifier l'installation (rouvrir le terminal si nécessaire) :

```powershell
node --version   # doit afficher v22.x ou supérieur
```

## 2. Activer le bridge MCP dans LapinBIM

1. Ouvrir LapinBIM desktop avec un projet (nouveau ou existant).
2. Menu **? → Connect an AI agent…** (ou **File → Connect an AI agent…**).
3. La fenêtre vérifie Node.js, affiche **le chemin du script** `lapin-mcp.mjs`
   dans votre installation, et donne les commandes à copier pour chaque client.
4. **Copier le chemin exact** affiché — il servira dans la configuration ci-dessous.

## 3. Connecter un client MCP

Le bridge est un serveur MCP **stdio** : il suffit de lancer `node` avec le
chemin du script `lapin-mcp.mjs`.

**Claude Code** (depuis un terminal) :

```powershell
claude mcp add lapin -- node "C:\\chemin\\vers\\lapin-mcp.mjs"
```

**Clients avec configuration `mcpServers`** (Claude Desktop,
Gemini CLI, autres) — ajouter dans les settings :

```json
{
  "mcpServers": {
    "lapin": { "command": "node", "args": ["C:\\chemin\\vers\\lapin-mcp.mjs"] }
  }
}
```

Redémarrer le client après modification de la configuration.

**Plusieurs projets LapinBIM ouverts** : préciser lequel avec la variable
d'environnement `LAPIN_PROJECT` (fragment du nom du projet) ou `LAPIN_PORT`.

## 4. Exemple d'utilisation

Une fois connecté, demander à l'agent, par exemple :

- « What is in my Lapin project? » → l'agent appelle d'abord `lapin_info`, puis
  `lapin_overview` (étages, éléments par classe).
- « List the walls of the ground floor » → `lapin_elements` / `lapin_model`.
- « Add a wall of 8 metres on the ground floor » → `lapin_execute` avec la commande
  `architecture.addWall` (les longueurs sont en mètres).
- « What are the quantities of this slab? » → `lapin_quantities`.
- « Save the project » → `lapin_save`.

Outils principaux du bridge : `lapin_info`, `lapin_find`, `lapin_describe`,
`lapin_overview`, `lapin_elements`, `lapin_model`, `lapin_aggregate`,
`lapin_execute`, `lapin_query`, `lapin_quantities`, `lapin_documents`,
`lapin_undo`, `lapin_redo`, `lapin_save`.

## 5. Précautions

- Un agent peut se tromper : vérifier ce qu'il a fait et annuler (`Ctrl+Z`) les
  étapes indésirables. Chaque modification de l'agent est un pas d'undo unique.
- Le bridge ne touche qu'à la machine locale ; ce que le client MCP envoie à son
  fournisseur (cloud) relève des conditions de ce client — lire les conditions
  avant de confier un projet confidentiel.
- LapinBIM est aussi pilotable par **Python** (package `lapinbim` fourni avec
  l'application, notebooks Jupyter dans le panel Script) — voir la documentation.

## Références

- Guide utilisateur LapinBIM : <https://lapinbim.com/docs/index.html>
  (section « Connect an AI agent »)
- Documentation du bridge MCP :
  <https://github.com/Ciuntuc-BIM-Studio/lapin/blob/main/docs/user/mcp.md>
- Téléchargement : <https://lapinbim.com/download>
- Node.js : <https://nodejs.org/fr/download/>
