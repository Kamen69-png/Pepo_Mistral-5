"""Extrait les murs d'un plan PDF (rectangles d'épaisseur constante) et génère un IFC4.

Usage :
  python3 extract_ifc.py <fichier.pdf> <page_index> <sortie.ifc> [scale_mm_per_pt] [wall_height_m]

La géométrie des murs est extraite des rectangles vectoriels du PDF :
- ép. ~7.6 pts  -> murs extérieurs (220 mm)
- ép. ~3.8 pts  -> cloisons (110 mm)
L'échelle par défaut (29.10 mm/pt) est calibrée sur ces épaisseurs ; elle peut être
ajustée en argument pour correspondre aux cotes du plan (ex. emprise 18020 mm).

Dépendances : pymupdf, ifcopenshell
"""
import sys
import json

import pymupdf
import ifcopenshell
from ifcopenshell import api


def extract_walls(pdf_path, page_index):
    doc = pymupdf.open(pdf_path)
    page = doc[page_index]
    walls = []
    for d in page.get_drawings():
        for item in d["items"]:
            if item[0] != "re":
                continue
            r = item[1]
            w, h = r.width, r.height
            mn, mx = min(w, h), max(w, h)
            if mn <= 0 or mx / mn < 3:
                continue
            if r.y1 < 140:  # bordure haute de page
                continue
            if r.x1 < 185 and r.y1 - r.y0 > 500:  # bordure gauche
                continue
            if mn > 12 or mx > 400:  # zones épaisses / cadrages
                continue
            ep = round(mn, 2)
            if 7.0 <= ep <= 8.5:
                typ = "ext220"
            elif 3.0 <= ep <= 4.5:
                typ = "cloison110"
            else:
                continue
            walls.append({
                "type": typ, "orient": "H" if w > h else "V",
                "x0": round(r.x0, 2), "y0": round(r.y0, 2),
                "x1": round(r.x1, 2), "y1": round(r.y1, 2),
                "ep_pts": ep, "long_pts": round(mx, 2),
            })
    return walls


def build_ifc(walls, out, scale, wall_h):
    f = api.run("project.create_file", version="IFC4")
    ce = f.create_entity
    guid = ifcopenshell.guid.new

    def point(x, y, z=0.0):
        return ce("IfcCartesianPoint", Coordinates=(x, y, z))

    def direction(x, y, z):
        return ce("IfcDirection", DirectionRatios=(x, y, z))

    def placement_3d(x, y, z=0.0):
        return ce("IfcAxis2Placement3D", Location=point(x, y, z))

    def extruded(dx, dy, dz, x, y, z=0.0):
        profile = ce("IfcRectangleProfileDef", ProfileType="AREA", XDim=dx, YDim=dy)
        return ce("IfcExtrudedAreaSolid", SweptArea=profile, Position=placement_3d(x, y, z),
                  ExtrudedDirection=direction(0, 0, 1), Depth=dz)

    def shape_of(solid):
        rep = ce("IfcShapeRepresentation", ContextOfItems=context,
                 RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=(solid,))
        return ce("IfcProductDefinitionShape", Representations=(rep,))

    context = ce("IfcGeometricRepresentationContext", ContextIdentifier="Body", ContextType="Model",
                 CoordinateSpaceDimension=3, Precision=1e-5,
                 WorldCoordinateSystem=ce("IfcAxis2Placement3D", Location=point(0, 0, 0)),
                 TrueNorth=direction(0, 1, 0))
    metre = ce("IfcSIUnit", UnitType="LENGTHUNIT", Name="METRE")
    project = ce("IfcProject", GlobalId=guid(), Name="Reconstitution plan PDF",
                 RepresentationContexts=(context,),
                 UnitsInContext=ce("IfcUnitAssignment", Units=(metre,)))
    site = ce("IfcSite", GlobalId=guid(), Name="Site")
    building = ce("IfcBuilding", GlobalId=guid(), Name="Bâtiment")
    storey = ce("IfcBuildingStorey", GlobalId=guid(), Name="Ground floor", Elevation=0.0)
    for rel, objs in ((project, (site,)), (site, (building,)), (building, (storey,))):
        ce("IfcRelAggregates", GlobalId=guid(), RelatingObject=rel, RelatedObjects=objs)

    y_max = max(max(w["y0"], w["y1"]) for w in walls)

    def conv(x_pdf, y_pdf):
        return x_pdf * scale, (y_max - y_pdf) * scale

    elements = []
    # Dalle sur emprise des murs extérieurs
    ext = [w for w in walls if w["type"] == "ext220"] or walls
    xs = [w["x0"] for w in ext] + [w["x1"] for w in ext]
    ys = [w["y0"] for w in ext] + [w["y1"] for w in ext]
    x0m, x1m = min(xs) * scale, max(xs) * scale
    y0m, y1m = (y_max - max(ys)) * scale, (y_max - min(ys)) * scale
    slab = ce("IfcSlab", GlobalId=guid(), Name="Dalle", ObjectPlacement=ce("IfcLocalPlacement",
             RelativePlacement=placement_3d(x0m, y0m)),
             Representation=shape_of(extruded(x1m - x0m, y1m - y0m, 0.20, x0m, y0m, -0.20)))
    elements.append(slab)

    for i, w in enumerate(walls):
        dx = abs(w["x1"] - w["x0"]) * scale
        dy = abs(w["y1"] - w["y0"]) * scale
        xa, ya = conv(min(w["x0"], w["x1"]), max(w["y0"], w["y1"]))
        name = f"Mur ext {i}" if w["type"] == "ext220" else f"Cloison {i}"
        wall = ce("IfcWall", GlobalId=guid(), Name=name,
                  ObjectPlacement=ce("IfcLocalPlacement", RelativePlacement=placement_3d()),
                  Representation=shape_of(extruded(max(dx, 0.011), max(dy, 0.011), wall_h, xa, ya)))
        elements.append(wall)

    ce("IfcRelContainedInSpatialStructure", GlobalId=guid(),
       RelatedElements=tuple(elements), RelatingStructure=storey)
    f.write(out)
    return len(elements)


if __name__ == "__main__":
    pdf, page_idx, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    scale = float(sys.argv[4]) / 1000.0 if len(sys.argv) > 4 else 0.02910
    wall_h = float(sys.argv[5]) if len(sys.argv) > 5 else 3.00
    walls = extract_walls(pdf, page_idx)
    n = build_ifc(walls, out, scale, wall_h)
    print(f"{out} : {n} éléments ({len(walls)} murs), échelle {scale*1000:.2f} mm/pt, haut. mur {wall_h} m")
