"""Reconstitue un plan DXF à partir d'un PDF vectoriel.

Chaîne : PDF (plans vectoriels) → extraction des lignes → entities DXF.
Fonctionne sur les PDF contenant de la géométrie vectorielle (pas un scan).
Pour un PDF scanné, il faudrait d'abord de l'OCR + de l'analyse d'image.

Usage : python3 pdf_to_dxf.py entree.pdf sortie.dxf
Dépendances : PyMuPDF (fitz), ezdxf
"""
import sys

import ezdxf
import pymupdf


def extract_segments(pdf_path):
    """Extrait les segments de lignes du PDF vectoriel."""
    doc = pymupdf.open(pdf_path)
    segments = []
    for page in doc:
        for drawing in page.get_drawings():
            for item in drawing["items"]:
                if item[0] == "l":  # ligne
                    p1, p2 = item[1], item[2]
                    segments.append(((p1.x, p1.y), (p2.x, p2.y)))
                elif item[0] == "re":  # rectangle
                    r = item[1]
                    pts = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
                    for i in range(4):
                        segments.append((pts[i], pts[(i + 1) % 4]))
    return segments


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    pdf_path, out = sys.argv[1], sys.argv[2]

    segments = extract_segments(pdf_path)
    print(f"Segments extraits du PDF : {len(segments)}")

    doc = ezdxf.new("R2018")
    doc.layers.add("REconstitue", color=7)
    msp = doc.modelspace()
    for p1, p2 in segments:
        msp.add_line(p1, p2, dxfattribs={"layer": "REconstitue"})

    doc.saveas(out)
    print(f"Fichier DXF écrit : {out}")

    # Validation : relecture
    check = ezdxf.readfile(out)
    n = len(check.modelspace().query("LINE"))
    print(f"  Lignes DXF relues : {n}")
    assert n == len(segments)
    print("Validation PDF→DXF : OK")


if __name__ == "__main__":
    main()
