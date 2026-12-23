"""Génère un fichier IFC4 natif (BIM ouvert) : une maison démo.

Éléments produits : projet, site, bâtiment, étage, 4 murs, une dalle,
un pilier et une porte, avec géométrie par extrusion.

Usage : python3 generate_ifc.py [sortie.ifc]
Dépendance : ifcopenshell (>= 0.9)
"""
import sys

import ifcopenshell
from ifcopenshell import api


def guid():
    return ifcopenshell.guid.new()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "maison_demo.ifc"

    f = api.run("project.create_file", version="IFC4")
    ce = f.create_entity

    def point(x, y, z=0.0):
        return ce("IfcCartesianPoint", Coordinates=(x, y, z))

    def direction(x, y, z):
        return ce("IfcDirection", DirectionRatios=(x, y, z))

    def placement_3d(x, y, z=0.0):
        return ce("IfcAxis2Placement3D", Location=point(x, y, z))

    def local_placement(x=0.0, y=0.0, z=0.0):
        return ce("IfcLocalPlacement", RelativePlacement=placement_3d(x, y, z))

    def extruded_box(name, dx, dy, dz, x, y, z=0.0):
        """Solide par extrusion d'un rectangle dx * dy sur dz."""
        profile = ce(
            "IfcRectangleProfileDef",
            ProfileType="AREA",
            ProfileName=name,
            XDim=dx,
            YDim=dy,
        )
        solid = ce(
            "IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=placement_3d(x, y, z),
            ExtrudedDirection=direction(0, 0, 1),
            Depth=dz,
        )
        representation = ce(
            "IfcShapeRepresentation",
            ContextOfItems=context,
            RepresentationIdentifier="Body",
            RepresentationType="SweptSolid",
            Items=(solid,),
        )
        return ce(
            "IfcProductDefinitionShape",
            Name=name,
            Representations=(representation,),
        )

    def product(ifc_class, name, shape=None, x=0.0, y=0.0, z=0.0):
        return ce(
            ifc_class,
            GlobalId=guid(),
            Name=name,
            ObjectPlacement=local_placement(x, y, z),
            Representation=shape,
        )

    # Unités : mètre. NB : ifcopenshell 0.9 rejette l'attribut Dimensions
    # sur IfcSIUnit ; il est optionnel en IFC4, on l'omet.
    metre = ce(
        "IfcSIUnit",
        UnitType="LENGTHUNIT",
        Name="METRE",
    )
    units = ce("IfcUnitAssignment", Units=(metre,))

    # Contexte géométrique
    context = ce(
        "IfcGeometricRepresentationContext",
        ContextIdentifier="Body",
        ContextType="Model",
        CoordinateSpaceDimension=3,
        Precision=1e-5,
        WorldCoordinateSystem=ce("IfcAxis2Placement3D", Location=point(0, 0, 0)),
        TrueNorth=direction(0, 1, 0),
    )

    project = ce(
        "IfcProject",
        GlobalId=guid(),
        Name="Maison démo",
        RepresentationContexts=(context,),
        UnitsInContext=units,
    )

    # Hiérarchie spatiale : site > bâtiment > étage
    site = product("IfcSite", "Site démo")
    building = product("IfcBuilding", "Bâtiment démo")
    storey = product("IfcBuildingStorey", "Rez-de-chaussée")

    def aggregate(relating, related, name):
        return ce(
            "IfcRelAggregates",
            GlobalId=guid(),
            Name=name,
            RelatingObject=relating,
            RelatedObjects=related,
        )

    aggregate(project, (site,), "Site")
    aggregate(site, (building,), "Bâtiment")
    aggregate(building, (storey,), "Étage")

    # Géométrie : maison de 8 m x 6 m, murs de 3 m de haut, épaisseur 0.2 m
    W, D, H, T = 8.0, 6.0, 3.0, 0.2
    elements = [
        # Dalle : 8 x 6 x 0.2, de z=-0.2 à 0
        product("IfcSlab", "Dalle", extruded_box("Dalle", W, D, 0.2, 0, 0, -0.2)),
        # Mur sud
        product("IfcWall", "Mur Sud", extruded_box("MurSud", W, T, H, 0, 0, 0)),
        # Mur nord
        product("IfcWall", "Mur Nord", extruded_box("MurNord", W, T, H, 0, D - T, 0)),
        # Mur ouest
        product("IfcWall", "Mur Ouest", extruded_box("MurOuest", T, D - 2 * T, H, 0, T, 0)),
        # Mur est
        product("IfcWall", "Mur Est", extruded_box("MurEst", T, D - 2 * T, H, W - T, T, 0)),
        # Pilier central 0.3 x 0.3
        product("IfcColumn", "Pilier", extruded_box("Pilier", 0.3, 0.3, H, W / 2, D / 2, 0)),
        # Porte 1.0 x 2.1 dans le mur sud
        product("IfcDoor", "Porte", extruded_box("Porte", 1.0, 0.1, 2.1, W / 2 - 0.5, -0.05, 0)),
    ]

    ce(
        "IfcRelContainedInSpatialStructure",
        GlobalId=guid(),
        Name="Contenu étage",
        RelatedElements=tuple(elements),
        RelatingStructure=storey,
    )

    f.write(out)
    print(f"Fichier IFC écrit : {out}")

    # Validation : relecture et comptage
    check = ifcopenshell.open(out)
    for cls in ("IfcProject", "IfcSite", "IfcBuilding", "IfcBuildingStorey",
                "IfcWall", "IfcSlab", "IfcColumn", "IfcDoor"):
        print(f"  {cls}: {len(check.by_type(cls))}")


if __name__ == "__main__":
    main()
