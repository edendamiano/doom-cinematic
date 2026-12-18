from pathlib import Path
import os, zipfile, bpy
folder=Path('release_check').resolve()
folder.mkdir(exist_ok=True)
with zipfile.ZipFile(Path(os.getenv('DOOM_OUTPUT','release'))/'Doom-Studio.zip') as z:
 assert z.testzip() is None
 for n in z.namelist():
  if not n.endswith('.blend'):continue
  p=folder/Path(n).name;p.write_bytes(z.read(n))
  bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
  s=bpy.context.scene
  assert s.camera is not None and s.render.film_transparent and s.render.engine=='CYCLES'
  assert not list(bpy.data.libraries)
  assert not [img for img in bpy.data.images if img.source=='FILE' and img.filepath and not img.packed_file]
  assert s.render.filepath.startswith('//'),s.render.filepath
  assert not bpy.data.texts and not [a for a in bpy.data.actions]
  assert not [x for x in bpy.utils.blend_paths(absolute=False) if x.startswith(('/Users/','/home/'))]
  meshes=[x for x in s.objects if x.type=='MESH'];assert len(meshes)>40
  print(p.name,len(meshes),sum(len(o.data.polygons) for o in meshes))

