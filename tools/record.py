"""Record actual South Shore gameplay with Movie Maker, FFmpeg and ffprobe.

Writes into a fresh private project to keep the player's settings, saves
and the game's window dimensions intact. Run from any working directory.
"""
from pathlib import Path
import argparse
import json
from itertools import groupby
import os
import re
import shutil
import subprocess
import tempfile

BASE = Path(__file__).resolve().parents[1]
FILMS = BASE / '.work' / 'south' / 'film'


def launch(args, log, where=BASE, timeout=780):
    with log.open('wb') as stream:
        result = subprocess.run(args, cwd=where, stdout=stream, stderr=subprocess.STDOUT, timeout=timeout)
    data = log.read_text(encoding='utf-8', errors='replace')
    if result.returncode or re.search(r'^(?:SCRIPT ERROR|ERROR|FATAL|REEL ERROR|WARNING: .*leaked)', data, re.M):
        raise RuntimeError(f'Check {log}\n{data[-1300:]}')
    return data


def streams(file):
    output = subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', file])
    items = json.loads(output)['streams']
    return {s['codec_type']: s for s in items}


def check(file, size, frames, final=False):
    tracks = streams(file)
    v, a = tracks['video'], tracks['audio']
    if (v['width'], v['height']) != size or int(v['nb_frames']) != frames or v['r_frame_rate'] != '30/1':
        raise ValueError(f'Frame count or resolution failed for {file}')
    if a['channels'] != 2 or int(a['sample_rate']) != 48000:
        raise ValueError(f'Stereo capture failed for {file}')
    if final and (a['codec_name'] != 'aac' or v['codec_name'] != 'h264' or abs(float(a['duration'])-frames/30) > .07):
        raise ValueError(f'Check encoders and audio duration for {file}')


def loudness(file, log):
    data = launch(['ffmpeg', '-hide_banner', '-nostats', '-i', file, '-vn', '-af', 'ebur128=peak=true',
                   '-f', 'null', '-'], log)
    integrated = float(re.findall(r'I:\s+(-?[.\d]+) LUFS', data)[-1])
    peak = float(re.findall(r'Peak:\s+(-?[.\d]+) dBFS', data)[-1])
    if integrated < -55. or peak >= 0.:
        raise ValueError(f'Unexpected level, check {log}')
    return integrated, peak


def verify_motion(source, report, frames):
    # On macOS an occluded Movie Maker window can retain the correct timing
    # while encoding an old framebuffer. A valid stream header alone misses it.
    rendered = re.search(r'^(\d+) frames at 30 FPS ', report, re.M)
    if not rendered or int(rendered[1]) != frames:
        raise ValueError('Lost renders. Record again without other windows covering the game.')
    hashes = source.with_suffix('.md5')
    launch(['ffmpeg', '-v', 'error', '-xerror', '-threads', '3', '-i', source, '-an',
            '-vf', 'scale=200:-2:flags=area', '-f', 'framemd5', '-y', hashes], source.with_suffix('.scan'))
    pixels = [l.split(',')[-1].strip() for l in hashes.read_text().splitlines() if l and not l.startswith('#')]
    if len(pixels) != frames:
        raise ValueError('Decoded and scheduled frame counts differ')
    moving = {'dependencies', 'research order', 'astrolabe', 'arrival at Central', 'valley', 'coal',
              'old river crossing', 'packet', 'charter', 'building', 'town', 'restored crossing',
              'mirror pass', 'forecast', 'fifth anniversary'}
    cuts = re.findall(r'^REEL (\S+) (.+?) month=', report, re.M)
    if "white elm" in dict(cuts).values():
        moving = {"white elm", "bank", "roofline", "wet stone", "waterworks", "lanterns", "foundation", "raising"}
        expected = moving | {"trial", "foundation", "raising", "delivery", "hope", "pilot"}
    else:
        expected = moving if 'inland sea' in dict(cuts).values() else {'dependencies', 'research order', 'astrolabe'}
    if not cuts or cuts[-1][1] != 'end' or expected.difference(name for _, name in cuts):
        raise ValueError('Missing shot cues')
    for (start, name), (end, _) in zip(cuts, cuts[1:]):
        if name not in moving:
            continue
        sequence = pixels[round(30*float(start)):round(30*float(end))]
        if not sequence:
            raise ValueError(f'Empty shot: {name}')
        longest = max(sum(1 for _ in entries) for _, entries in groupby(sequence))
        if longest > 4:
            raise ValueError(f'Frozen camera in {name} for {longest} frames')
    print(f'Decoded {frames} frame fingerprints, checked {len(expected & moving)} moving shots', flush=True)


def chapter_track(shot_log, frames, path):
    # The engine records cuts in game time. Round back to real frame numbers
    # so the accelerated rehearsal and the final recording share one index.
    cuts = {name: round(30*float(t)) for t, name in re.findall(r'^REEL (\S+) (.+?) month=', shot_log, re.M)}
    if 'white elm' in cuts:
        title = '白榆湾营建'
        parts = [('title', '白榆湾之冬'), ('bank', '西台林地'), ('trial', '试排与估价'),
                 ('foundation', '投资开工'), ('raising', '砌筑与封顶'), ('delivery', '住宅交付'),
                 ('hope', '希望与迁居'), ('pilot', '河务局与集中供热'), ('lanterns', '入夜')]
    elif 'inland sea' in cuts:
        title = '五冬试玩'
        parts = [('title', '大陆与南岸'), ('dependencies', '南岸研究院'),
                 ('research order', '安排研究次序'), ('arrival at Central', '灯港夜车与山谷'),
                 ('survey', '西岸勘测'), ('astrolabe', '尘带星历'),
                 ('bridge decision', '断桥与应急调度'), ('packet', '白榆湾建城'),
                 ('restored crossing', '长桥坪与镜山口'), ('forecast', '六个月预报与运路'),
                 ('yearbook', '五冬复盘'), ('fifth anniversary', '灯港之夜')]
    else:
        title = '南岸研究院'
        parts = [('title', '联测的两项前置'), ('research order', '安排研究次序'), ('astrolabe', '主研进度')]
    entries = [(cuts[cue], name) for cue, name in parts]
    if entries[0][0] != 0 or not all(a[0] < b[0] for a, b in zip(entries, entries[1:]+[(frames, '')])):
        raise ValueError('Missing or out-of-order chapter marks')
    sheet = [';FFMETADATA1', 'title=天幕 · 南岸复兴 — '+title]
    for index, (start, label) in enumerate(entries):
        end = entries[index+1][0] if index+1 < len(entries) else frames
        sheet.extend(['[CHAPTER]', 'TIMEBASE=1/30', f'START={start}', f'END={end}', 'title='+label])
    path.write_text('\n'.join(sheet)+'\n', encoding='utf-8')
    return entries


def check_chapters(output, expected):
    result = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_chapters', '-of', 'json', output]))
    actual = [(round(30*float(c['start_time'])), c['tags']['title']) for c in result['chapters']]
    if actual != expected:
        raise ValueError(f'Incorrect chapter times or titles for {output}')


def compress(source, output, size, frames, report):
    check(source, size, frames)
    track = output.with_suffix('.ffmeta')
    marks = chapter_track(report, frames, track)
    level, peak = loudness(source, source.with_suffix('.levels'))
    # One fixed gain for the whole take, leaving the spatial mix intact.
    db = min(-18.-level, -2.1-peak)
    print(f'Input {level} LUFS, true peak {peak} dB. Gain {db:+.1f} dB', flush=True)
    launch(['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-n', '-i', source,
            '-f', 'ffmetadata', '-i', track, '-map', '0:v', '-map', '0:a', '-map_metadata', '1', '-map_chapters', '1',
            '-vf', 'scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p',
            '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-threads', '5',
            '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-af', f'volume={db:.2f}dB', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', output],
           output.with_suffix('.encode'))
    check(output, size, frames, True)
    check_chapters(output, marks)
    launch(['ffmpeg', '-v', 'error', '-xerror', '-i', output, '-f', 'null', '-'], output.with_suffix('.verify'))
    level, peak = loudness(output, output.with_suffix('.levels'))
    print(f'{output}   {frames} frames   {level} LUFS   {peak} dBTP', flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('editor', nargs='?', default=os.getenv('GODOT', 'godot'))
    cli.add_argument('--test', action='store_true', help='accelerated rehearsal')
    cli.add_argument('--only', choices=['academy', 'tour', 'parcels'])
    opts = cli.parse_args()
    binary = shutil.which(opts.editor)
    if not binary or not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        cli.error('This tool uses Godot 4.8, ffmpeg and ffprobe')
    editor = Path(binary).resolve()
    FILMS.mkdir(exist_ok=True, parents=True)
    root = Path(tempfile.mkdtemp(prefix='play-', dir=FILMS))
    print(root, flush=True)
    size = (1920, 1200)
    with tempfile.TemporaryDirectory(dir=root) as sandbox:
        folder = Path(sandbox)
        for name in ('art', 'audio', 'scenes', 'data', 'ui', 'sim', 'tests'):
            shutil.copytree(BASE/name, folder/name, ignore=shutil.ignore_patterns('.DS_Store', '__pycache__'))
        project = (BASE/'project.godot').read_text(encoding='utf-8')
        for dim, amount in zip(('width', 'height'), size):
            project = re.sub(f'window_{dim}_override=[0-9]+', f'window_{dim}_override={amount}', project)
        (folder/'project.godot').write_text(project + '\n[editor]\nmovie_writer/mjpeg_quality=0.945\n', encoding='utf-8')
        launch([editor, '--headless', '--import', '--log-file', root/'import.engine'], root/'import.log', folder)
        for mode in ([opts.only] if opts.only else ['academy', 'tour', 'parcels']):
            dst = root/mode
            dst.mkdir()
            print('Recording', mode, flush=True)
            source = dst/'timeline.avi'
            script = 'parcel_film' if mode == 'parcels' else 'film'
            data = launch([editor, '--write-movie', source, '--fixed-fps', '30', '--log-file', dst/'film.log',
                           '--script', f'res://tests/{script}.gd', '--quit-after', '5500', '--',
                           '--live-art', '--listen', f'--qa-dir={dst}/saves', mode,
                           *([f'--stills={dst}/stills'] if mode == 'parcels' else []), *(['short'] if opts.test else [])],
                          dst/'run.log', folder)
            result = re.search(r'^FILM frames=(\d+) orders=(\d+) checks=(\d+) errors=0$', data, re.M)
            expected_orders = {'tour': 56, 'parcels': 37}
            if not result or (mode in expected_orders and int(result.group(2)) != expected_orders[mode]):
                raise RuntimeError(f'Incomplete recording in {dst}')
            print(result[0], flush=True)
            verify_motion(source, data, int(result.group(1)))
            compress(source, dst/(mode+'.mp4'), size, int(result.group(1)), data)


if __name__ == '__main__':
    main()
