"""Slice meshes for the Prusa CORE One(+) with OrcaSlicer's Prusa profiles, PETG.

Usage: python3 embosser/slice_coreone.py <outdir> <mesh.stl> ...

The OrcaSlicer CLI resolves only one level of "inherits", and the Prusa presets are 3 to 4
levels deep, so every preset is flattened over its full chain first.
"""
import glob, json, os, subprocess, sys

ORCA = os.path.expanduser("~/.local/bin/orca")
PROF = os.path.expanduser("~/Applications/orcaslicer/squashfs-root/resources/profiles/Prusa")
VARIANTS = {
    "std": ("Prusa CORE One 0.4 nozzle", "0.20mm STRUCTURAL @CORE One 0.4", "Prusa Generic PETG @CORE One"),
    "hf": ("Prusa CORE One HF 0.4 nozzle", "0.20mm SPEED @CORE One HF 0.4", "Prusa Generic PETG @CORE One HF 0.4"),
}


def flat(kind, name):
    chain = []
    while name:
        d = json.load(open(f"{PROF}/{kind}/{name}.json"))
        chain.append(d)
        name = d.get("inherits", "")
    out = {}
    for d in reversed(chain):
        out.update(d)
    out["inherits"] = ""
    return out


outdir, meshes = sys.argv[1], sys.argv[2:]
for v, (machine, process, filament) in VARIANTS.items():
    md = flat("machine", machine)
    md["name"] = machine
    pd = flat("process", process)
    pd.update(name=f"embosser tuned {v}", sparse_infill_density="25%", wall_loops="3",
              brim_type="outer_only", brim_width="5", curr_bed_type="High Temp Plate",
              compatible_printers=[machine], compatible_printers_condition="")
    fd = flat("filament", filament)
    fd.update(name=filament, compatible_printers=[machine], compatible_printers_condition="")
    paths = {}
    for k, d in (("machine", md), ("process", pd), ("filament", fd)):
        paths[k] = os.path.join(outdir, f"{k}_{v}.json")
        json.dump(d, open(paths[k], "w"), indent=1)
    od = os.path.join(outdir, v)
    os.makedirs(od, exist_ok=True)
    r = subprocess.run([ORCA, "--slice", "0", "--load-settings", f"{paths['machine']};{paths['process']}",
                        "--load-filaments", paths["filament"], "--arrange", "1", "--outputdir", od] + meshes,
                       capture_output=True, text=True)
    g = sorted(glob.glob(f"{od}/plate_*.gcode"))
    print(v, "exit", r.returncode, g, (r.stdout + r.stderr)[-300:] if not g else "")
