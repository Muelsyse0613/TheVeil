"""Prepare a separate 1920 × 1200 Movie Maker project, with no changes to game files."""
from pathlib import Path
from shutil import copy2, copytree, ignore_patterns
import re
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'.work'/'camera'
DEST.mkdir(exist_ok=True, parents=True)
for name in ['art','audio','data','scenes','sim','ui']:
    copytree(ROOT/name,DEST/name,dirs_exist_ok=True,ignore=ignore_patterns('.DS_Store','__pycache__'))
(DEST/'tests').mkdir(exist_ok=True)
copy2(ROOT/'tests'/'film.gd',DEST/'tests'/'film.gd')
project=(ROOT/'project.godot').read_text()
for dim,px in [('width',1920),('height',1200)]:
    project=re.sub(rf'window/size/window_{dim}_override=\d+',f'window/size/window_{dim}_override={px}',project)
project+='\n[editor]\nmovie_writer/mjpeg_quality=0.97\n'
(DEST/'project.godot').write_text(project)
print(f'Capture project written to {DEST}')
