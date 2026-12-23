# Démos de modélisation architecturale open source

Quatre démonstrateurs produits par prompt → code → fichier natif, testés avec
**ifcopenshell 0.9**, **ezdxf 1.4**, **PyMuPDF 2.3** (Python 3.12).

## Contenu

| Dossier | Démo | Fichier produit | Statut |
|---------|------|-----------------|--------|
| `ifc/` | IFC4 natif (BIM ouvert) | `maison_demo.ifc` | ✅ Validé géométriquement (7 solides, kernel ifcopenshell) |
| `dxf/` | Plan 2D coté | `plan_demo.dxf` | ✅ Relu sans erreur |
| `blender/` | **Fichier Blender natif** + script générateur | `maison_demo.blend` | ✅ Produk avec Blender 4.5.18 LTS headless, rouvert et dimensions validées (7 objets) |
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

Le fichier `blender/maison_demo.blend` s'ouvre directement dans Blender.
Pour le régénérer : `blender --background --python blender/maison_demo.py`
(le script sauvegarde le `.blend` à côté de lui en mode headless).

## Limites connues

- **IFC** : ifcopenshell 0.9 rejette l'attribut `Dimensions` de `IfcSIUnit` et
  certains `float` sur `IfcDimensionalExponents` (bugs du wrapper) ; le script
  les contourne. L'API high-level (`ifcopenshell.api`) a changé en 0.9.
- **Blender** : le `.blend` natif a été produit avec Blender 4.5.18 LTS téléchargé
  headless dans le sandbox de génération (bibliothèques X11 installées via apt).
  Le script `maison_demo.py` reste fourni pour régénérer ou modifier le modèle.
- **PDF scanné** : la chaîne PDF→DXF ne fonctionne que sur du PDF **vectoriel**.
  Un scan nécessite OCR + analyse d'image (fiabilité moindre).
- **DWG** : format propriétaire, non pris en charge (nécessite un convertisseur
  ODA ou LibreDWG).
- **MCP LapinBIM** : le bridge MCP de LapinBIM ne fonctionne qu'avec l'app
  desktop ouverte sur la machine locale (engine sur `127.0.0.1`) ; il n'est pas
  accessible depuis la session de génération. Voir le guide pas à pas dans
  [`lapinbim/README.md`](lapinbim/README.md) (Node.js 22+, connexion MCP, exemple).
