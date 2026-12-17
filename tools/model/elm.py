"""Build White Elm Bend using only the standard library.

Run python3 tools/model/elm.py from the project. No shared library rebuild
or game simulation is required.
"""
from elm_base import Bend
import elm_land, elm_street, elm_quay, elm_ship, elm_town, elm_blocks, elm_industry

def build():
    p=Bend()
    elm_land.make(p)
    elm_street.make(p)
    elm_quay.make(p)
    elm_ship.make(p)
    elm_town.make(p)
    elm_blocks.make(p)
    elm_industry.make(p)
    return p

if __name__=='__main__':
    build().save()
