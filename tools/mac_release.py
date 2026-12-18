"""Archive and validate an exported South Shore application on macOS.

Usage after Godot export
    python3 tools/mac_release.py /path/to/Godot builds/0.3/天幕.app
The signed application is treated as read-only. Files and executable modes
are verified on an independent ditto extraction before the ZIP is published.
"""
import argparse
import hashlib
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work" / "south" / "delivery"
FAIL = re.compile(r"^\s*(?:ERROR:|SCRIPT ERROR:|FATAL:|WARNING: .*leaked|RELEASE |FAIL )", re.M)


def require(valid, reason):
    if not valid:
        raise RuntimeError(reason)


def run(where, key, *args, stamp=None, timeout=180):
    log = where / (key + ".log")
    print(key, flush=True)
    result = subprocess.run(args, cwd=where, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=timeout)
    log.write_bytes(result.stdout)
    txt = result.stdout.decode("utf-8", "replace")
    require(result.returncode == 0 and not FAIL.search(txt), f"Failed. See {log}\n{txt[-840:]}")
    if stamp:
        marker = re.search(stamp, txt, re.M)
        require(marker is not None, f"Missing {stamp}. See {log}")
        print(" ", marker.group(0), flush=True)
    return txt


def files(app):
    for item in sorted(app.rglob("*")):
        if item.name == ".DS_Store":
            continue
        require(not item.is_symlink(), f"Unexpected symlink {item}")
        yield item


def fingerprint(app):
    data = {}
    for file in files(app):
        if file.is_file():
            digest = hashlib.sha256()
            with file.open("rb") as handle:
                for section in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(section)
            data[file.relative_to(app).as_posix()] = (file.stat().st_mode & 0o777, digest.hexdigest())
    return data


def confirm(editor, app, stage, rounds):
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    require(info["CFBundleIdentifier"] == "org.tianmu.southshore.parcels" and
            info["CFBundleShortVersionString"] == "0.3.0", f"Incorrect bundle {app}")
    exe = app / "Contents/MacOS" / info["CFBundleExecutable"]
    pack, = (app / "Contents/Resources").glob("*.pck")
    run(stage, "signature", "codesign", "--verify", "--all-architectures", "--deep", "--strict", "--verbose=2", app)
    run(stage, "universal", "lipo", exe, "-verify_arch", "arm64", "x86_64")
    # Release templates do not execute external scripts. Verify the native
    # process first, then use the matching editor with just its shipped pack.
    run(stage, "executable", exe, "--log-file", stage / "mac.engine", "--quit-after", "260",
        "--", "--fit-window", "--verify-package", "--qa-dir=" + str(stage / "native"),
        stamp=r"^Metal .*Using Device .*")
    tests = [("deployment", "1440x900", r"^DEPLOYMENT orders=56 frames=37 checks=503 errors=0$"),
             ("acoustics", "1440x900", r"^ACOUSTICS mix checks=383 errors=0$")]
    for j in range(1, rounds):
        tests.append(("deployment", "1280x800" if j % 2 else "1920x1080",
                      r"^DEPLOYMENT orders=56 frames=37 checks=503 errors=0$"))
    for i, (script, size, marker) in enumerate(tests):
        label = str(i + 1) + "-" + script
        where = stage / label
        where.mkdir()
        run(stage, label, editor, "--log-file", stage / (label + ".engine"),
            "--resolution", size, "--audio-driver", "Dummy", "--path", where, "--main-pack", pack,
            "--script", ROOT / "tests" / (script + ".gd"), "--quit-after", "3000", "--",
            "--verify-package", "--listen", "--live-art", "--qa-dir=" + str(where),
            "--route-file=" + str(ROOT / "tests" / "winter_routes.json"), stamp=marker)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("editor")
    cli.add_argument("app", type=Path)
    cli.add_argument("--rounds", type=int, default=2, choices=range(1, 5))
    opts = cli.parse_args()
    editor = shutil.which(opts.editor)
    if not editor:
        cli.error("Pass the path to Godot 4.8 standard")
    app = opts.app.resolve()
    require(app.is_dir() and app.name == "天幕.app", f"Expected an exported 天幕.app at {app}")
    WORK.mkdir(exist_ok=True, parents=True)
    stage = Path(tempfile.mkdtemp(prefix="mac-", dir=WORK))
    print(f"Logs and images in {stage}", flush=True)
    archive = stage / "天幕-南岸复兴-macOS.zip"
    before = fingerprint(app)
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6) as pack:
        for file in [app, *files(app)]:
            pack.write(file, file.relative_to(app.parent))
    with zipfile.ZipFile(archive) as pack:
        require(pack.testzip() is None, "ZIP CRC failed")
        for entry in pack.infolist():
            require(entry.flag_bits & 0x800, "Missing UTF-8 filename flag")
    # A cloud-backed Desktop can attach com.apple.FinderInfo to any new
    # bundle directory. Verify pristine bytes outside the synced folder.
    with tempfile.TemporaryDirectory(prefix="tianmu-verify-") as tmp:
        run(stage, "extract", "ditto", "-x", "-k", archive, tmp)
        unpacked = Path(tmp) / app.name
        require(fingerprint(unpacked) == before, "Changed file bytes or executable permissions")
        confirm(Path(editor).resolve(), unpacked, stage, opts.rounds)
        require(fingerprint(unpacked) == before, "Running changed the app")
    target = app.parent / archive.name
    archive.replace(target)
    print(f"PASS {len(before)} files. {target}", flush=True)


if __name__ == "__main__":
    main()
