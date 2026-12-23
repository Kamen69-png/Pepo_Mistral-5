# Démos de modélisation architecturale open source

Quatre démonstrateurs produits par prompt → code → fichier natif, testés avec
**ifcopenshell 0.9**, **ezdxf 1.4**, **PyMuPDF 2.3** (Python 3.12).

## Contenu

| Dossier | Démo | Fichier produit | Statut |
|---------|------|-----------------|--------|
| `ifc/` | IFC4 natif (BIM ouvert) | `maison_demo.ifc` | ✅ Validé géométriquement (7 solides, kernel ifcopenshell) |
| `dxf/` | Plan 2D coté | `plan_demo.dxf` | ✅ Relu sans erreur |
| `blender/` | Script Blender (bpy) | — (à exécuter dans Blender) | ✅ Syntaxe validée, runtime non testable ici |
| `pdf2dxf/` | Reconstitution PDF vectoriel → DXF | `reconstitue.dxf` | ✅ 10 segments réconciliés |

## Maison démo

Toutes les démos décrivent la même maison : **8 m × 6 m**, murs de **3 m** de
haut et **0,2 m** d'épaisseur, avec dalle, 4 murs, un pilier central et une porte.

## Utilisation

```bash
pip install ifcopenshell ezdxf PyMuPDF

python3 ifc/generate_ifc.py maison_demo.ifc     # fichier IFC4 natif
python3 dxf/generate_dxf.py plan_demo.dxf       # plan DXF coté
python3 pdf2dxf/pdf_to_dxf.py plan.pdf out.dxf  # PDF vectoriel → DXF
```

Le script Blender s'ouvre dans Blender (Scripting → Open → Run), ou en ligne de
commande : `blender --background --python blender/maison_demo.py`.

## Limites connues

- **IFC** : ifcopenshell 0.9 rejette l'attribut `Dimensions` de `IfcSIUnit` et
  certains `float` sur `IfcDimensionalExponents` (bugs du wrapper) ; le script
  les contourne. L'API high-level (`ifcopenshell.api`) a changé en 0.9.
- **Blender** : non installable dans le sandbox de génération (pas de module
  `bpy` pour Python 3.12) ; le script est à exécuter sur une machine avec Blender.
- **PDF scanné** : la chaîne PDF→DXF ne fonctionne que sur du PDF **vectoriel**.
  Un scan nécessite OCR + analyse d'image (fiabilité moindre).
- **DWG** : format propriétaire, non pris en charge (nécessite un convertisseur
  ODA ou LibreDWG).
- **MCP Blender/LapinBIM** : aucun connecteur MCP disponible dans la session de
  génération. [Lapin](https://lapinbim.com) est un modéliseur BIM open source
  natif IFC dont le moteur expose un WebSocket local, interopérable par du code
  sur une machine locale.
