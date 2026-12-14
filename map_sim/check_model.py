"""Check that web/model.js gives the same delays as src/bus_priority_sim.py (needs Node).

Runs the full 20,000-trip Monte Carlo with the Python RNG, feeds the same starts and dwells to
the JavaScript port, and compares trip by trip and the means in results/bus_priority.md.

Run:  python map_sim/check_model.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import bus_priority_sim as B  # noqa: E402

MODES = ("none", "today", "loop", "v2x")


def main():
    rng = np.random.default_rng(7)           # same draws as bus_priority_sim.main()
    starts = rng.uniform(0, B.CYCLE, B.N_TRIPS)
    dwells = np.clip(rng.normal(B.DWELL_MEAN, B.DWELL_SD, (B.N_TRIPS, len(B.STOPS_BEFORE))), 5, None)
    py = {m: np.array([B.trip(m, s, d) for s, d in zip(starts, dwells)]) for m in MODES}
    js_src = f"""
const M = (() => {{ global.window = {{}}; require({json.dumps(str(HERE / 'web' / 'data.js'))});
                   return window.BALMES.model; }})();
const {{ trip }} = require({json.dumps(str(HERE / 'web' / 'model.js'))});
const inp = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = {{}};
for (const m of {json.dumps(MODES)}) out[m] = inp.starts.map((s, i) => trip(M, m, s, inp.dwells[i]).delay);
process.stdout.write(JSON.stringify(out));
"""
    res = subprocess.run(["node", "-e", js_src], input=json.dumps(
        dict(starts=starts.tolist(), dwells=dwells.tolist())), capture_output=True, text=True, check=True)
    js = {m: np.array(v) for m, v in json.loads(res.stdout).items()}
    ok = True
    for m in MODES:
        diff = np.abs(py[m] - js[m]).max()
        ok &= diff < 1e-9
        print(f"{m:6s} Python mean {py[m].mean():6.1f} s   JS mean {js[m].mean():6.1f} s   max trip diff {diff:.1e} s")
    print("OK: the map runs the report's model" if ok else "MISMATCH")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
