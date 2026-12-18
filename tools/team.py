"""Inspect parallel file ownership and prepare disposable Godot test copies."""
from pathlib import Path
from fnmatch import fnmatchcase
from collections import defaultdict
import argparse
import subprocess
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCOPES = {
    'chart': ['art/atlas02/*', 'tools/cartography/*', 'scenes/world/plate.gd*',
              'tests/plate.gd*', 'docs/02/CARTOGRAPHY.md'],
    'elm': ['tools/model/elm*.py', 'art/models/elm*',
            'scenes/regions/elm_river.gd*', 'tests/elm.gd*', 'docs/02/ELM.md'],
    'frontier': ['tools/model/frontier*.py', 'art/models/region_[GHIJLM].*',
                 'art/models/frontier*', 'scenes/regions/traffic.gd', 'scenes/regions/atmosphere.gd',
                 'tests/frontier.gd*', 'docs/02/FRONTIER.md'],
    'annex': ['tools/model/annex*.py', 'art/models/annex*', 'tests/annex.gd*', 'docs/02/ANNEX.md'],
    'sound': ['audio/*', 'art/licenses/FieldRecordings.txt', 'tools/ambience*.py', 'tools/sound.py',
              'tools/recordings.json', 'tools/fieldrecordings.py', 'tools/instruments.json',
              'tests/acoustics.gd*', 'tests/sound_ui.gd*', 'tests/faders.gd*', 'docs/02/SOUND.md'],
    'survey': ['tools/survey/*', 'art/survey/*', 'docs/02/PHOTOS.md'],
    'dies': ['tools/dies/*', 'art/dies/*', 'docs/02/DIES.md'],
    'cabinet': ['tools/cabinet/*', 'art/cabinet/*', 'docs/02/CABINET.md'],
    'letterpress': ['tools/letterpress.py','art/fonts/NorthLine.ttf','docs/02/TYPE.md'],
    'fittings': ['tools/fittings/*','art/fittings/*','docs/02/FITTINGS.md'],
    'chamber': ['tools/chamber/*','art/chamber/*','docs/02/CHAMBER.md'],
    'academy': ['tools/orrery.py','art/meridian/*','art/shaders/meridian.gdshader*','ui/academy.gd*','tests/planner.gd*','docs/02/ACADEMY.md'],
    'archiver': ['sim/archive.gd*','tests/archives.gd*','tests/archive_folio.gd*'],
    'winters': ['tests/winters.gd*','tests/winter_routes.json','docs/02/ROUTES.md'],
    'land': ['data/parcels.json','tools/model/land03*.py','art/models/land03*',
             'art/models/region_[ABCFK].glb*','art/surfaces/wear_[ABCFK].png*',
             'scenes/regions/land03.gd*','tests/land03.gd*','tests/verges.gd*','tools/wear.gd','docs/03/LAND.md'],
    'quarters': ['tools/model/quarter*.py','art/models/quarter*','art/shaders/quarter*',
                 'scenes/regions/quarters.gd*','scenes/regions/quarter_crew.gd*','tests/quarter_crew.gd*',
                 'tests/quarters.gd*','docs/03/CREW.md','docs/03/QUARTERS.md'],
    'people': ['sim/hope.gd*','sim/people.gd*','data/people.json','sim/ledger.gd*','sim/dispatch.gd*',
               'sim/market.gd*','data/markets.json','tests/people.gd*','tests/five_towns.gd*','docs/03/FIVE_TOWNS.md','docs/03/PEOPLE.md'],
    'parcels': ['art/instruments/plat_*','tools/instruments/survey.py',
                'sim/parcels.gd*','sim/towns.gd*','sim/primer.gd*','data/towns.json',
                'ui/survey*.gd*','ui/borough.gd*','scenes/regions/boundaries.gd*','scenes/regions/ground_index.gd*',
                'tests/permit_input.gd*','tests/letters.gd*','tests/survey.gd*','tests/parcels.gd*','tests/district_lots.gd*'],
    'winter-lab': ['art/instruments/thermograph*','art/models/steam03*','scenes/regions/steam03.gd*','tests/steam03.gd*',
                   'tools/model/steam03*.py','docs/03/STEAM.md','sim/elm_weather.gd*','data/elm_weather.json','tests/winter_lab.gd*',
                   'ui/observatory.gd*','tests/weather_desk.gd*','docs/03/WINTER.md'],
    'integration': []
}

def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8')

def owner(name):
    match = [k for k, patterns in SCOPES.items() if any(fnmatchcase(name,p) for p in patterns)]
    if len(match)>1:
        raise ValueError(f'{name} belongs to multiple scopes {match}')
    return match[0] if match else 'integration'

def changes():
    paths = set()
    for args in [('diff','--name-only','-z','--no-renames','HEAD'),
                 ('ls-files','-z','--others','--exclude-standard')]:
        paths.update(x for x in git(*args).split('\0') if x)
    return sorted(paths)

def prepare(scope):
    root = ROOT / '.work' / 'team'
    root.mkdir(exist_ok=True,parents=True)
    out = Path(tempfile.mkdtemp(prefix=scope+'-',dir=root))
    for folder in ('art','audio','data','sim','scenes','ui','tests'):
        shutil.copytree(ROOT/folder,out/folder,ignore=shutil.ignore_patterns(
            '__pycache__','.DS_Store','.godot','.work','*.part'))
    for f in ('project.godot','export_presets.cfg'):
        shutil.copy2(ROOT/f,out/f)
    print(git('rev-parse','--short','HEAD').strip(), 'plus working files')
    print(out)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['list','status','prepare'])
    parser.add_argument('scope',nargs='?',choices=list(SCOPES))
    opts=parser.parse_args()
    if opts.action=='prepare':
        if not opts.scope: parser.error('prepare requires a scope')
        prepare(opts.scope)
        return
    groups=defaultdict(list)
    if opts.action=='status':
        for f in changes():groups[owner(f)].append(f)
    else:
        groups.update(SCOPES)
        groups['integration']=['remaining files']
    for key,items in groups.items():
        if not opts.scope or opts.scope==key:
            print(f'[{key}]',len(items))
            print(*items, sep='\n')

if __name__=='__main__':
    main()
