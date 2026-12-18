"""Run South Shore scenario tests with isolated save slots and logs."""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]
WORK = BASE / '.work' / 'south'
LOGS = WORK / 'validation'
CASES = {'quarter_crew':3471,'verges':6161,'steam03':15,'winter_lab':25486,'parcels':2975,'people':7000,'balance':70000,'quarters':2708,'land03':8900,'expedition': 37, 'market': 8500, 'winters': 450000, 'archives': 1760, 'cities': 7600, 'research': 7000, 'relief': 190000, 'elm': 563, 'acoustics': 383, 'frontier': 2036, 'annex': 8796, 'plate': 862}
WINDOW = {'archive_folio':37,'permit_input':84,'five_towns':11464, 'weather_desk':38, 'letters':29, 'survey':95, 'fieldwork': 39, 'ferries': 18, 'docket': 22, 'charter': 24, 'astrolabe': 9, 'planner': 88, 'stores': 37, 'fullplay': 277, 'handbook': 53, 'interaction': 194, 'display': 113, 'lenses': 68000, 'sound_ui': 63, 'faders': 72}
BAD = re.compile(r'^\s*(?:SCRIPT ERROR|ERROR|FATAL|[A-Za-z]+ Error:|WARNING: .*leaked|FAIL\b)', re.M)

def execute(editor, label, cmd, pattern, expect, seconds):
    print(label, flush=True)
    code = -1
    try:
        res = subprocess.run([editor, '--path', '.', '--log-file', str(LOGS / (label+'.engine')), *cmd],
            cwd=BASE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=seconds)
        code, output = res.returncode, res.stdout
    except subprocess.TimeoutExpired as exc:
        output = (exc.stdout or b'') + b'\nTIMEOUT\n'
    text = re.sub(r'\x1b\[[\d;]+m', '', output.decode('utf8','replace'))
    (LOGS / (label+'.log')).write_text(text, encoding='utf8')
    match = re.search(pattern, text, flags=re.M)
    if code or not match or BAD.search(text) or (expect and int(match[1]) < expect):
        print(text[:1800] + ('\n...\n' + text[-900:] if len(text)>1800 else ''), file=sys.stderr)
        print(f'FAIL {label}, status {code}, expected {expect} or more checks',file=sys.stderr)
        return False
    print('  ' + match[0].strip(), flush=True)
    return True

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('editor', nargs='?', default=os.getenv('GODOT', 'godot'))
    cli.add_argument('--graphics', action='store_true', help='include Metal rendering and UI input tests')
    cli.add_argument('--extended', action='store_true', help='include second console skin at 130% text, alternate resolutions')
    cli.add_argument('--only', nargs='+', choices=sorted(set(CASES) | set(WINDOW)))
    cli.add_argument('--skip-import', action='store_true', help='only if this copy of the project is already imported')
    cli.add_argument('--shots', action='store_true', help='write selected test frames to .work/south/shots/<test-size>')
    opts = cli.parse_args()
    exe = shutil.which(opts.editor)
    if not exe:
        cli.error('Pass the path to the standard Godot 4.8 editor binary')
    exe = str(Path(exe).resolve())
    LOGS.mkdir(exist_ok=True, parents=True)
    if not opts.skip_import and not execute(exe, 'import', ['--headless', '--import'], r'^Godot Engine v4\.8\.stable.*', 0, 420):
        return 1
    batch = []
    for case, minimum in CASES.items():
        batch.append((case, minimum, '', []))
    if opts.graphics or opts.extended or (opts.only and set(opts.only) & set(WINDOW)):
        batch.append(('plate', 1787, '1440x900', []))
        for case, minimum in WINDOW.items():
            if case == 'faders':
                if opts.extended or (opts.only and case in opts.only):
                    batch.append((case, minimum, '2560x1600', ['--test-background']))
                continue
            batch.append((case, minimum, '1440x900', ['--listen'] if case == 'sound_ui' else []))
            if opts.extended:
                if case == 'display':
                    batch.append((case, minimum, '1280x800', ['--fit-window']))
                    continue
                if case == 'sound_ui':
                    batch.append((case, minimum, '1280x800', ['--listen']))
                    continue
                batch.append((case, minimum, '1280x800', ['big','cabin']))
        if opts.extended:
            for size in ('1280x800', '1920x1080', '2560x1600'):
                batch.append(('plate', 1787, size, []))
    results = []
    scratch = Path(tempfile.mkdtemp(prefix='saves-',dir=LOGS))
    for case, minimum, size, args in batch:
        if opts.only and case not in opts.only:
            continue
        label = case + ('-'+size if size else '')
        pattern = r'^' + case.upper() + r' .*checks=(\d+) errors=0$'
        if case == 'land03':
            pattern = r'^LAND checks=(\d+) failures=0$'
        if case == 'steam03':
            pattern = r'^STEAM03 checks=(\d+) failures=0$'
        if case in ('quarters', 'quarter_crew', 'verges'):
            pattern = '^' + case.upper() + r' checks=(\d+) failures=0$'
        mode = ['--headless']
        if size:
            mode = ['--resolution', size, '--audio-driver','Dummy']
            if case == 'plate':
                mode.append('--disable-render-loop')
                pattern = pattern.replace(' .*checks', ' regions=12 edges=28 frames=20 checks')
            if opts.shots:
                args += ['shots', '--shots-dir=res://.work/south/shots/'+label]
        args += ['--qa-dir=res://'+str((scratch / label).relative_to(BASE))]
        cmd = [*mode,'--script','res://tests/'+case+'.gd', '--quit-after', '2500' if size else '500', '--', *args]
        results.append(execute(exe, label, cmd, pattern, minimum, 300 if size else 120))
    print(f'Passed {sum(results)}/{len(results)}. Logs in {LOGS.relative_to(BASE)}')
    return 0 if results and all(results) else 1

if __name__ == '__main__':
    sys.exit(main())
