"""Publish the locally signed Tianmu application on a verified read-only Mac disk.

Use the archive produced by mac_release.py and screenshots from check.py --extended
--shots. All mounts are private, read-only and detached before publication.
"""
from pathlib import Path
import argparse
import base64
import html
import os
import plistlib
import shutil
import tempfile
import zipfile

from mac_release import ROOT, WORK, confirm, fingerprint, require, run

GUIDE = '从白榆湾开始.html'
DISK = '天幕-南岸复兴-macOS.dmg'


def guide(shots):
    html_text = (ROOT / 'tools' / 'welcome03.html').read_text(encoding='utf8')
    media = {'font': ROOT / 'art/fonts/NorthPost.ttf',
             'west': ROOT / 'docs/03/stills/west.png',
             'practice': shots / 'weather_desk-1440x900' / 'practice.png'}
    for shot in ('trial', 'building', 'delivery'):
        media[shot] = shots / 'survey-1440x900' / (shot + '.png')
    for name, path in media.items():
        marker = '@@' + name + '@@'
        require(html_text.count(marker) == 1, 'Missing slot ' + name)
        data = path.read_bytes()
        if name != 'font':
            require(data.startswith(b'\x89PNG\r\n\x1a\n'), f'Invalid screenshot {path}')
        html_text = html_text.replace(marker, base64.b64encode(data).decode('ascii'))
    licence = (ROOT / 'art/licenses/Zhuque-LICENSE.txt').read_text(encoding='utf8')
    html_text = html_text.replace('@@license@@', html.escape(licence))
    require('@@' not in html_text, 'Unresolved template')
    return html_text.encode('utf8')


def mac_image(editor, stage, archive, page):
    app_name = '天幕.app'
    package = archive.parent / app_name
    require(package.is_dir(), f'Keep the exported application beside {archive}')
    before = fingerprint(package)
    # Validate the known release ZIP before extracting it in a fresh directory.
    with zipfile.ZipFile(archive) as handle:
        require(handle.testzip() is None, 'Bad ZIP checksum')
        require(len(handle.namelist()) == len(set(handle.namelist())), 'Duplicate ZIP path')
        for info in handle.infolist():
            path = Path(info.filename)
            require(path.is_relative_to(app_name) and '..' not in path.parts and
                    (info.external_attr >> 16) & 0o170000 != 0o120000, f'Invalid archive member {path}')
    target = stage / DISK
    with tempfile.TemporaryDirectory(prefix='tianmu-disc-') as temp:
        root = Path(temp)
        payload = root / 'payload'
        payload.mkdir()
        run(stage, 'extract', '/usr/bin/ditto', '-x', '-k', archive, payload)
        app = payload / app_name
        require(fingerprint(app) == before, 'The exported bundle and the archive differ')
        (payload / GUIDE).write_bytes(page)
        (payload / 'Applications').symlink_to('/Applications', target_is_directory=True)
        run(stage, 'image', '/usr/bin/hdiutil', 'create', '-srcfolder', payload, '-volname',
            '天幕 · 南岸复兴 0.3.0', '-fs', 'HFS+', '-format', 'UDZO', '-imagekey',
            'zlib-level=7', target, timeout=360)
        run(stage, 'image-check', '/usr/bin/hdiutil', 'verify', target)
        mount = root / 'mounted'
        mount.mkdir()
        run(stage, 'attach', '/usr/bin/hdiutil', 'attach', '-readonly', '-nobrowse',
            '-noautoopen', '-mountpoint', mount, target)
        try:
            app = mount / app_name
            require(os.statvfs(mount).f_flag & os.ST_RDONLY, 'Mount is writable')
            require(os.readlink(mount / 'Applications') == '/Applications', 'Missing destination')
            require((mount / GUIDE).read_bytes() == page, 'Damaged field guide')
            require(fingerprint(app) == before, 'Mounted file bytes or mode differ')
            confirm(editor, app, stage, 1)
            info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
            native = app / 'Contents/MacOS' / info['CFBundleExecutable']
            for mode in ('white-elm', 'elm-winter'):
                store = stage / mode
                store.mkdir()
                run(stage, mode, native, '--log-file', stage / (mode + '.engine'),
                    '--quit-after', '195', '--', '--verify-package', '--fit-window',
                    '--live-art', '--listen', '--' + mode, '--qa-dir=' + str(store),
                    stamp=r'^Metal .*Using Device .*')
                exercise = 'WhiteElm' if mode == 'white-elm' else 'WinterLab48'
                require((store / exercise).is_dir(), f'Failed to enter {exercise}')
                print('  entered', exercise, flush=True)
        finally:
            run(stage, 'detach', '/usr/bin/hdiutil', 'detach', mount)
    return target


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('editor')
    cli.add_argument('archive', type=Path)
    cli.add_argument('--shots', type=Path, default=ROOT / '.work/south/shots')
    cli.add_argument('--out', type=Path)
    cli.add_argument('--guide-only', action='store_true')
    args = cli.parse_args()
    archive = args.archive.resolve()
    dest = args.out.resolve() if args.out else archive.parent
    dest.mkdir(exist_ok=True, parents=True)
    page = guide(args.shots)
    if not args.guide_only:
        binary = shutil.which(args.editor)
        require(binary, 'Pass the Godot 4.8 standard editor')
        WORK.mkdir(exist_ok=True, parents=True)
        stage = Path(tempfile.mkdtemp(prefix='disc03-', dir=WORK))
        print('Disk check', stage, flush=True)
        disk = mac_image(Path(binary).resolve(), stage, archive, page)
        disk.replace(dest / DISK)
        print('PASS', dest / DISK)
    (dest / GUIDE).write_bytes(page)
    print('GUIDE', dest / GUIDE)


if __name__ == '__main__':
    main()
