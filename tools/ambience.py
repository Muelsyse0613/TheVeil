"""South Shore additions to the local field recordings.

    python3 tools/ambience.py

Use the same numpy/scipy/ffmpeg environment and verified cache as sound.py.
Only writes the four new loops. No downloading or game state is involved.
"""
from pathlib import Path
import hashlib
import json

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

import sound as studio
from sound import bed, db, eq, focus, level, n, rate, rms, room, take, tone

DEST = Path(__file__).resolve().parents[1] / "audio" / "ambience"
SOURCES = {345846, 352436, 585743, 659002, 665087, 686057, 731459,
           758858, 832099, 832100, 837996}


def verify():
    manifest = json.loads(Path(__file__).with_name("recordings.json").read_text())
    rows = {int(row["id"]): row for row in manifest}
    for source in sorted(SOURCES):
        row = rows[source]
        raw = studio.work / "raw" / (str(source) + ".mp3")
        if row["license"] != "CC0-1.0" or hashlib.sha256(raw.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Unexpected source or manifest for {source}")


def steady(x, headroom=10.5):
    """Linked gain ride for the heavy downstroke and knocks on the jetty."""
    hop = n(.006)
    peaks = np.maximum.reduceat(np.max(np.abs(x), axis=1), np.arange(0, len(x), hop))
    env = ndimage.maximum_filter1d(peaks, 23)
    gain = np.minimum(1., rms(x) * db(headroom) / np.maximum(1.e-9, env))
    gain = ndimage.gaussian_filter1d(gain, 5)
    return x * np.interp(np.arange(len(x)) / hop, np.arange(len(gain)), gain)[:, None]


def bus(*layers):
    # Calibrate each take at its own stereo RMS. Disjoint microphone perspectives
    # keep the close splash and the distant wash independent in each ear.
    length = min(len(x) for x, _, _, _ in layers)
    return sum(focus(x[:length], pan, width) * db(gain) / rms(x[:length])
               for x, gain, pan, width in layers)


def print_loop(dest, name, frames, overlap):
    k = n(overlap)
    x = steady(frames, 12.2)
    u = np.linspace(0., np.pi / 2, k)[:, None]
    x[:k] = x[-k:] * np.cos(u) + x[:k] * np.sin(u)
    x = x[:-k]
    x -= np.mean(x, axis=0)
    x *= min(db(-23.) / rms(x), db(-4.5) / np.abs(x).max())
    y = np.rint(x * 32767.).astype("<i2")
    if len(y) < n(10) or not np.isfinite(x).all():
        raise ValueError(f"Bad take {name}")
    mono = level(rms(x.mean(axis=1)) / rms(x))
    seam = rms(x[0] - x[-1]) / rms(np.diff(x, axis=0))
    if mono < -3.1 or seam > 3.:
        raise ValueError((name, "mono dB", mono, "loop join", seam))
    wavfile.write(dest / (name + ".wav"), rate, y)
    print(f"{name:10} {len(y)/rate:6.3f}s  peak {level(np.abs(x).max()):5.1f}  "
          f"rms {level(rms(x)):5.1f}  mono {mono:5.2f}  join {seam:.2f}")


def wash():
    # The river microphone contains high bird calls. Keep the weight of hull
    # impacts there, and get the finer spray from two clean shoreline takes.
    hull = bed(758858, 13.4, 37.1, 103, 1190, -5., -.4, .81)
    hull = signal.sosfiltfilt(signal.butter(6, 1310, fs=rate, output="sos"), hull, axis=0)
    boards = bed(758858, 2.99, 24.96, 158, 732, -4., -1., .8)
    spray = bed(659002, 8.8, 31.35, 335, 6390, -3., 0., .92)
    return bus((hull, 0, -.16, .61), (boards, -4.1, .24, .66),
               (steady(spray), -.7, .04, .86))


def piston():
    # This separate, lower band travels further than the water on the paddles.
    beam = bed(832099, 152.42, 171.07, 73, 1970, -5., -1., .78)
    rod = bed(832100, 122.04, 142., 135, 3040, -5., 0., .91)
    valve = bed(686057, 1.57, 21.62, 267, 3500, -5., 0., .71)
    drive = bus((steady(beam, 8.4), 0, -.06, .58), (steady(rod), -5.6, .23, .41),
                (valve, -8.4, -.03, .72))
    return room(drive, -17., True)[:len(drive)]


def rafters():
    # Wind against timber and loose shutters, with short moments of joinery
    # extracted from an old mill. No occupants in an abandoned post.
    room_wind = bed(837996, 41.36, 68.14, 84, 3140, -1.1, -1.8, .57)
    firs = bed(352436, 4.47, 31.71, 230, 4110, -4., .8, .44)
    wood = tone(eq(take(345846, 20.5, 39.42), 248, 2705), -2, -5)
    track = np.zeros_like(room_wind)
    for time, start, length, gain in [(3.67, 3.9, 1.74, -1.), (12.28, 1.6, 1.03, -1.6),
                                      (19.62, 12.6, 2.13, 0.)]:
        creak = studio.edge(wood[n(start):n(start + length)].copy(), .31, .4)
        track[n(time):n(time) + len(creak)] = creak * db(gain)
    return bus((room_wind, 0., .04, .9), (firs, -5.7, -.04, .88),
               (room(track, -12.), -12., .08, .73))


def orrery():
    # The workshop is behind an interior wall. A measured room return and a
    # band-limited escapement are subordinate to rain at the window.
    glass = bed(665087, 11.32, 41.2, 192, 3420, -3.2, -1.1, .58)
    distant = bed(837996, 309., 339.42, 93, 1960, -3., -1.2, .69)
    escapement = bed(832100, 135.42, 163.4, 329, 3580, -3.4, -.8, .87)
    wheel = bed(345846, 8.76, 37.1, 216, 1100, -4., -.8, .62)
    bronze = bus((steady(escapement, 8.5), 0., .24, .53), (wheel, -5.1, .31, .65))
    bronze = room(bronze, -8.8)[:len(bronze)]
    return bus((glass, -4.9, -.22, .93), (distant, 0., .13, .82),
               (bronze, -1., .04, .77))


def build(dest=DEST):
    verify()
    dest.mkdir(parents=True, exist_ok=True)
    for make, overlap in [(wash, 3.52), (piston, 2.77), (rafters, 3.22), (orrery, 3.65)]:
        print_loop(dest, make.__name__, make(), overlap)


if __name__ == "__main__":
    build()
