# Reconstitution par extraction géométrique directe

Méthode alternative à la reconstruction par prompt LLM : extraction des murs
**directement de la géométrie vectorielle du PDF**, puis génération d'un **IFC4**
fidèle par construction (ifcopenshell).

## Fichiers
- `extract_ifc.py` : script d'extraction + génération IFC (reproductible)
- `murs_rdc.json` : 50 murs extraits de la page 3 (RDC) du plan "House At Home 216sqm"
  en coordonnées PDF exactes (28 murs ext. ép. 7.56 pts, 22 cloisons ép. ~3.8 pts)
- `house_rdc_ifc.ifc` : IFC4 généré (50 murs + dalle), validé (51 solides kernel)

## Calibration d'échelle
Le facteur d'échelle est un **paramètre unique** :
- Défaut : 29.10 mm/pt (calé sur ép. 7.56 pts = 220 mm, 3.78 pts = 110 mm)
- La dalle générée fait 19.98 × 14.17 m alors que la cote du plan est 18020 × 12220 mm
  -> l'échelle devra être affinée (~27.9-28.5 mm/pt) après mesure dans LapinBIM.

Régénérer avec un facteur ajusté :
```
python3 extract_ifc.py "plan.pdf" 2 sortie.ifc 28.0 3.0
#                                                                 ^scale mm/pt ^hauteur mur m
```

## Import dans LapinBIM
1. Télécharger `house_rdc_ifc.ifc` depuis cette PR
2. Dans LapinBIM desktop : importer le fichier IFC (menu Fichier → Importer IFC)
3. Mesurer l'emprise du modèle importé et la comparer aux cotes du plan (18020 × 12220 mm)
4. Donner les dimensions mesurées pour affiner le facteur d'échelle

## Limites connues
- Les **ouvertures** (portes/fenêtres) ne sont pas encore extraites (rectangles de murs pleins)
- Seule la page 3 (RDC) est traitée ; les autres niveaux (P4, P5, P6) seront traités de la même façon
- La hauteur des murs (3.00 m par défaut) est à ajuster selon les coupes (étage = 3.60 m)
