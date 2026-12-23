"""Script Blender (bpy) : construit la maison démo en 3D.

À exécuter dans Blender : Scripting > Open > ce fichier > Run Script
(ou : blender --background --python maison_demo.py)

Crée : dalle, 4 murs, pilier, porte — dimensions identiques au plan DXF
et au modèle IFC (maison 8 m x 6 m, murs 3 m de haut, épaisseur 0.2 m).
"""
import bpy

W, D, H, T = 8.0, 6.0, 3.0, 0.2


def box(name, size, location, color=(0.8, 0.8, 0.8, 1.0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    mat = bpy.data.materials.new(name=f"MAT_{name}")
    mat.diffuse_color = color
    obj.data.materials.append(mat)
    return obj


# Nettoyer la scène de démo
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()

# Dalle : de z=-0.2 à 0
box("Dalle", (W, D, 0.2), (W / 2, D / 2, -0.1), (0.6, 0.6, 0.6, 1.0))
# Murs (hauteur H, posés sur la dalle)
box("Mur Sud", (W, T, H), (W / 2, T / 2, H / 2), (0.9, 0.9, 0.85, 1.0))
box("Mur Nord", (W, T, H), (W / 2, D - T / 2, H / 2), (0.9, 0.9, 0.85, 1.0))
box("Mur Ouest", (T, D - 2 * T, H), (T / 2, D / 2, H / 2), (0.9, 0.9, 0.85, 1.0))
box("Mur Est", (T, D - 2 * T, H), (W - T / 2, D / 2, H / 2), (0.9, 0.9, 0.85, 1.0))
# Pilier central
box("Pilier", (0.3, 0.3, H), (W / 2, D / 2, H / 2), (0.5, 0.5, 0.5, 1.0))
# Porte (bloquant l'ouverture du mur sud)
box("Porte", (1.0, 0.1, 2.1), (W / 2, 0, 1.05), (0.4, 0.25, 0.1, 1.0))

# Camera et lumière pour un rendu rapide
bpy.ops.object.camera_add(location=(W * 1.5, -D, H * 1.5))
camera = bpy.context.active_object
camera.rotation_euler = (1.1, 0, 0.9)
bpy.context.scene.camera = camera
bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))

print("Maison démo créée : 7 objets.")

# En mode headless (blender --background --python ...), sauvegarde le .blend natif
# à côté de ce script. Dans l'UI Blender, aucune sauvegarde automatique.
if bpy.app.background:
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maison_demo.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("Fichier Blender sauvegardé :", out)
