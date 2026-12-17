"""Record actual South Shore gameplay with Movie Maker, FFmpeg and ffprobe.

Writes into a fresh private project to keep the player's settings, saves
and the game's window dimensions intact. Run from any working directory.
"""
from pathlib import Path
import argparse
import json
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


def compress(source, output, size, frames):
    check(source, size, frames)
    level, peak = loudness(source, source.with_suffix('.levels'))
    # One fixed gain for the whole take, leaving the spatial mix intact.
    db = min(-18.-level, -2.1-peak)
    print(f'Input {level} LUFS, true peak {peak} dB. Gain {db:+.1f} dB', flush=True)
    launch(['ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-n', '-i', source,
            '-vf', 'scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p',
            '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-threads', '5',
            '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-af', f'volume={db:.2f}dB', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', output],
           output.with_suffix('.encode'))
    check(output, size, frames, True)
    launch(['ffmpeg', '-v', 'error', '-xerror', '-i', output, '-f', 'null', '-'], output.with_suffix('.verify'))
    level, peak = loudness(output, output.with_suffix('.levels'))
    print(f'{output}   {frames} frames   {level} LUFS   {peak} dBTP', flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('editor', nargs='?', default=os.getenv('GODOT', 'godot'))
    cli.add_argument('--test', action='store_true', help='accelerated rehearsal')
    cli.add_argument('--only', choices=['academy', 'tour'])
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
        for mode in ([opts.only] if opts.only else ['academy', 'tour']):
            dst = root/mode
            dst.mkdir()
            print('Recording', mode, flush=True)
            source = dst/'timeline.avi'
            data = launch([editor, '--write-movie', source, '--fixed-fps', '30', '--log-file', dst/'film.log',
                           '--script', 'res://tests/film.gd', '--quit-after', '5500', '--',
                           '--live-art', '--listen', f'--qa-dir={dst}/saves', mode, *(['short'] if opts.test else [])],
                          dst/'run.log', folder)
            result = re.search(r'^FILM frames=(\d+) orders=(\d+) checks=(\d+) errors=0$', data, re.M)
            if not result or (mode == 'tour' and int(result.group(2)) != 57):
                raise RuntimeError(f'Incomplete recording in {dst}')
            print(result[0], flush=True)
            compress(source, dst/(mode+'.mp4'), size, int(result.group(1)))


if __name__ == '__main__':
    main()
