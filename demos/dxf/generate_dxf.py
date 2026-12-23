"""Génère un plan DXF d'une maison démo (8 m x 6 m).

Calques : MURS, COTES, TEXTE. Inclut une cotation d'ensemble.

Usage : python3 generate_dxf.py [sortie.dxf]
Dépendance : ezdxf (>= 1.0)
"""
import sys

import ezdxf

W, D = 8.0, 6.0  # dimensions de la maison en mètres
T = 0.2          # épaisseur des murs


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "plan_demo.dxf"

    doc = ezdxf.new("R2018")
    doc.units = ezdxf.units.M
    msp = doc.modelspace()

    for name, color in (("MURS", 7), ("COTES", 3), ("TEXTE", 5)):
        doc.layers.add(name, color=color)

    # Contour extérieur (polyligne fermée)
    msp.add_lwpolyline(
        [(0, 0), (W, 0), (W, D), (0, D)], close=True, dxfattribs={"layer": "MURS"}
    )
    # Contour intérieur (emprise des murs)
    msp.add_lwpolyline(
        [(T, T), (W - T, T), (W - T, D - T), (T, D - T)],
        close=True,
        dxfattribs={"layer": "MURS"},
    )
    # Ouverture de porte dans le mur sud (1 m centré)
    msp.add_line((W / 2 - 0.5, 0), (W / 2 - 0.5, T), dxfattribs={"layer": "MURS"})
    msp.add_line((W / 2 + 0.5, 0), (W / 2 + 0.5, T), dxfattribs={"layer": "MURS"})

    # Cotes d'ensemble : largeur en bas, profondeur à gauche
    dim = msp.add_linear_dim(
        base=(0, -1.0), p1=(0, 0), p2=(W, 0),
        dimstyle="EZDXF", dxfattribs={"layer": "COTES"},
    )
    dim.render()
    dim = msp.add_linear_dim(
        base=(-1.0, 0), p1=(0, 0), p2=(0, D),
        angle=90, dimstyle="EZDXF", dxfattribs={"layer": "COTES"},
    )
    dim.render()

    # Texte : titre et dimensions
    msp.add_text("Maison démo — 8.00 x 6.00 m", height=0.4,
                 dxfattribs={"layer": "TEXTE"}).set_placement((0, D + 1.0))
    msp.add_text("Échelle : 1 unité = 1 m", height=0.25,
                 dxfattribs={"layer": "TEXTE"}).set_placement((0, D + 0.4))

    doc.saveas(out)
    print(f"Fichier DXF écrit : {out}")

    # Validation : relecture
    check = ezdxf.readfile(out)
    n_murs = len(check.modelspace().query('LWPOLYLINE[layer=="MURS"]'))
    n_cotes = len(check.modelspace().query("DIMENSION"))
    print(f"  Polylignes MURS : {n_murs}, cotes : {n_cotes}")
    assert n_murs == 2 and n_cotes == 2
    print("Validation DXF : OK")


if __name__ == "__main__":
    main()
