# Shared miniature instrument modelling tools

Each module needs just a function build(t). Only import math and Python libraries.
Coordinates are (x,y,z). Top left origin, x to the right, y down, z upwards towards the viewer. Positive rotation in x y plane appears clockwise. Angles are in radians. All units are nominal display pixels. Orthographic camera aligned to z. Light primarily upper left. Axes not rotated in user code. The helpers create geometry in Blender on your behalf and return None. Use string names of materials, no imports from the shared script.
* t.box(x,y,z,w,h,d,mat,b=0.,a=0.) — centre position, width height thickness, bevel b, angle a. Keep b < 0.5 minimum dimension.
* t.plate(x,y,z,w,h,d,mat,r=4.,b=.6,a=0.) — same with rounded 2D corners r. This is a solid.
* t.round(x,y,z,r,d,mat,b=0.,n=64) — cylinder aligned Z. z is centre, d is thickness.
* t.polygon(points,z,d,mat,b=0.) — arbitrary closed outline of 2D coordinate pairs, extruded in Z. Centre z; no holes.
* t.ring(x,y,z,r,tube,mat,n=72) — torus of major radius r, minor radius tube, both are radii.
* t.wire(points,r,mat,closed=False) — polyline of xyz points using cylinder profile hose with radius r.
* t.knob(x,y,z,r,mat='brass',depth=1.) — full ellipsoid centered at z, radii r,r,r*depth.
* t.screw(x,y,z,r=2.5,mat='steel',a=.55) — slotted flat head, position z is base of screw.
* t.gear(x,y,z,r,d,mat='bronze',teeth=24) — a solid spur gear, z centre, thickness d, tip radius r.
* t.lathe(x,y,profile,mat,n=80) — list of (radius,z) sections, automatically close last to first. Absolute z. Can be used for hollow rings and millwork.
* t.raw(verts,faces,mat,b=0.,smooth=False) — user-defined mesh, list of xyz, list of face index tuples, CCW (mathematical coords, x right y down the screen).
* t.arc(x,y,z,r,lo,hi,width,mat,n=48) — circular arc from lo to hi, width is full diameter.
Materials: 'black' (blackened steel), 'iron' (gunmetal), 'steel' (bright brushed silver), 'brass' (worn gold), 'bright' (lighter polished golden edge), 'bronze' (dark aged gold), 'copper', 'red' (claret lacquer), 'teal' (dark green enamel), 'ebony' (deep matte licorice), 'wood' (walnut), 'ivory' (parchment white), 'leather' (burgundy).

## Rendering

In the project root, use Blender 5.2.1 with Cycles. The command below writes the five transparent 3× plates to `art/instruments/`.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --threads 3 --python-exit-code 2 --python tools/instruments/machine.py -- calendar_case weather_case counters dispatch regulator
```

Use a single part name and append `--draft` for a 2× test render in `.work/<part>/proof.png`. Moving hands, signal lamps, Chinese labels and interactions are drawn in Godot.

## Land office

Use the same studio settings for the census register, month drum, ward index, plan stamp holder, tender console and river thermometers. The script exports six independent modules. Text, thermometer readings, the clock, the four stamp faces and changing action keys are drawn in Godot.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 2 --python tools/instruments/survey.py -- all
```

Use `plat_esc`, `plat_date`, `plat_index`, `plat_tray`, `plat_clerk` or `thermograph` instead of `all` to remake a single component. Append `--draft` to leave the shipped plate untouched.
