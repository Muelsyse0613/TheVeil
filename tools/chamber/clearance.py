"""Check whether the dome or service gallery clips the refractor's clear field."""
from math import tau
from mathutils.bvhtree import BVHTree

from forge import az, basis
from telescope import AXIS, PIVOT, DEC


def check(structure):
    # Test a plane of parallel rays just beyond the dew shield. Only solid
    # obstructions belong here, before adding the instrument and glowing dust.
    verts, faces = [], []
    for vs, fs, smooth in structure.groups.values():
        first = len(verts)
        verts.extend(vs)
        faces.extend(tuple(i + first for i in f) for f in fs)
    tree = BVHTree.FromPolygons(verts, faces)
    frame = basis(AXIS, DEC)
    start = PIVOT + AXIS * 4.219
    count = 0
    for r in [0.] + [.469 * j / 12 for j in range(1, 13)] + [.51]:
        for i in range(128 if r else 1):
            origin = start + frame @ az(i * tau / 128) * r
            hit, normal, face, distance = tree.ray_cast(origin, AXIS, 10.)
            if hit is not None:
                raise ValueError(f"Obstructed aperture at radius {r:.3f} m, contact {hit}")
            count += 1
    print(f"SLIT rays={count} obstructions=0", flush=True)
