"""Render the cabinet of state. Run with Blender --background --factory-startup."""
import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(HERE))

import studio
import reserves
import foundry
import survey
import papers

MODELS = {
    "treasury": reserves.purse,
    "food": reserves.harvest,
    "coal": foundry.wagon,
    "morale": foundry.lantern,
    "build": survey.divider,
    "teams": survey.expedition,
    "research": survey.telescope,
    "ledger": papers.register,
    "agenda": papers.envelope,
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=pathlib.Path, default=HERE.parents[1]/'art'/'cabinet')
    p.add_argument("--size",type=int,default=512)
    p.add_argument("--samples",type=int,default=72)
    p.add_argument("models",nargs="*")
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    for name in args.models or MODELS:
        scene=studio.begin(name)
        settings=MODELS[name]()
        studio.render(scene,out/(name+".png"),args.size,args.samples,**settings)

if __name__ == '__main__':
    main()
