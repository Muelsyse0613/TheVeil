"""Run isolated engine tests and fail on incomplete output, too.

python3 tools/check.py /path/to/Godot [--graphics] [--extended]
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / '.work' / 'validation'

def check_godot(exe, label, arguments, success, timeout):
    print(label, flush=True)
    try:
        result = subprocess.run([exe, '--path', '.', *arguments], cwd=ROOT, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                encoding='utf8', errors='replace', timeout=timeout)
    except subprocess.TimeoutExpired:
        (LOGS / (label+'.log')).write_text(f'TIMEOUT {label} after {timeout}s\n')
        print('TIMEOUT', label, file=sys.stderr)
        return False
    output = re.sub(r'\x1b\[[\d;]+m', '', result.stdout)
    (LOGS / (label + '.log')).write_text(output)
    found = re.search(success, output, flags=re.M)
    coverage = True
    if label.startswith('lenses-'):
        coverage = re.search(r'^CHART frames=192 total_names=\d+$', output, re.M)
    if label.startswith('acoustics-'):
        measured = re.search(r'^AUDIO_CHECKS=(\d+)$', output, re.M)
        coverage = measured and int(measured[1]) >= 220 and len(re.findall(r'^MIX ', output, re.M)) >= 23
    if result.returncode or not found or not coverage or re.search(r'^(?:SCRIPT ERROR|ERROR|FATAL|WARNING: .*leaked)', output, re.M):
        print(output[-2600:], file=sys.stderr)
        return False
    print('  ' + found[0].strip(), flush=True)
    return True

def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('godot', nargs='?', default=os.getenv('GODOT', 'godot'))
    ap.add_argument('--graphics', action='store_true', help='open test windows for UI and gesture tests')
    ap.add_argument('--extended', action='store_true', help='also check native size, widescreen lenses and audio')
    args = ap.parse_args()
    exe = shutil.which(args.godot)
    if not exe:
        ap.error('Pass the path to the Godot 4.8 standard editor binary')
    exe = str(Path(exe).resolve())
    LOGS.mkdir(exist_ok=True, parents=True)
    if not check_godot(exe, 'import', ['--headless', '--import'], r'Godot Engine v4\.8\.stable.*', 300):
        return 1
    headless = [
        ('run', r'^MONTHS=113 CHECKS=\d+ FAILURES=0$'),
        ('boundaries', r'^BOUNDARY_CHECKS=\d+ FAILURES=0$'),
        ('survey', r'^SURVEY_CHECKS=\d+ FAILURES=0$'),
    ]
    result = []
    for case, pattern in headless:
        result.append(check_godot(exe, case, ['--headless','--script','res://tests/'+case+'.gd'], pattern, 90))
    batch = []
    ui = r'^PLAYER +inputs=\d+ months=113 checks=\d+ errors=0$'
    gestures = r'^INTERACTION +inputs=\d+ checks=\d+ errors=0$'
    lenses = r'^LENSES +poses=1728 months=18 checks=\d+ errors=0$'
    if args.graphics or args.extended:
        batch += [('opening','1440x900',[],r'^M0_ERRORS=0$'),
                  ('advice','1280x800',[],r'^GUIDE inputs=\d+ checks=\d+ errors=0$'),
                  ('desks','1440x900',[],r'^DESKS inputs=\d+ checks=\d+ errors=0$'),
                  ('player','1440x900',['shots'],ui),
                  ('player','1280x800',['big','cabin'],ui),
                  ('interaction','1440x900',['shots'],gestures),
                  ('interaction','1280x800',[],gestures)]
    if args.extended:
        batch += [('lenses','1440x900',[],lenses),
                  ('lenses','1920x1080',[],lenses),
                  ('display','1280x800',['--fit-window'],r'^DISPLAY_ERRORS=0$'),
                  ('faders','2560x1600',['--test-background'],r'^FADERS inputs=\d+ checks=\d+ errors=0$'),
                  ('sound_ui','1440x900',['--listen','shots'],r'^SOUND_UI inputs=\d+ checks=\d+ errors=0$'),
                  ('sound_ui','1280x800',['--listen'],r'^SOUND_UI inputs=\d+ checks=\d+ errors=0$'),
                  ('acoustics','1440x900',['--listen'],r'^AUDIO_ERRORS=0$')]
    for case, size, opts, pattern in batch:
        label = f'{case}-{size}'
        # Repeatedly reopening the device can race CoreAudio. Only the sound
        # tests need real output. Keep all engine errors fatal in either mode.
        driver = [] if '--listen' in opts else ['--audio-driver','Dummy']
        # The atlas test explicitly renders each inspected view. This also
        # exercises the path used when the desktop occludes the window.
        render = ['--disable-render-loop'] if case == 'lenses' else []
        cli = [*driver,*render,'--resolution', size, '--script', 'res://tests/'+case+'.gd','--quit-after','6500','--', *opts]
        result.append(check_godot(exe, label, cli, pattern, 225))
    print(f'Passed {sum(result)}/{len(result)}. Logs in {LOGS.relative_to(ROOT)}')
    return 0 if result and all(result) else 1

if __name__ == '__main__':
    sys.exit(run())
