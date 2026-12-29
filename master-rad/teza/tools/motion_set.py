#!/usr/bin/env python3
"""A motion_run.py set as the input of gen_quality_tables.py: checks, repeatability floors, old-vs-new summary.

The tables print run1, one run exactly as measured (its images and per-probe values belong together); run2
only sets the floor, the largest |run1 - run2| of a score over the techniques. A mean of the two would be a
score no run produced, and the floor of single runs would not describe it.
"""
import itertools
import json
from pathlib import Path

METRICS = ("flip", "tflip", "motionPenalty", "cvvdpJod", "psnr", "ssim")
NAMES = {"flip": "FLIP", "tflip": "tFLIP", "motionPenalty": "lag", "cvvdpJod": "JOD",
         "psnr": "PSNR", "ssim": "SSIM"}
HIGHER_IS_BETTER = {"cvvdpJod", "psnr", "ssim"}
PROBES = ("dolly", "strafe", "reversal", "static")


class BadSet(ValueError):
    pass


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise BadSet(f"cannot read {path}: {e}") from e


def probe_values(record: dict) -> dict:
    """{(metric, probe): value} of what the per-probe table and the reversal/parked macros print."""
    out = {}
    for pair in record["perPair"]:
        out["tflip", pair["probe"]] = pair["tflip"]
        out["motionPenalty", pair["probe"]] = pair["motionPenalty"]
    for probe in PROBES:
        frames = [f["flip"] for f in record["perFrame"] if f["probe"] == probe]
        if frames and None not in frames:
            out["flip", probe] = sum(frames) / len(frames)
    for probe, jod in (record.get("cvvdpPerProbe") or {}).items():
        out["cvvdpJod", probe] = jod
    return out


def check(where: str, record: dict, metrics) -> None:
    empty = [m for m in metrics if record.get(m) is None]
    values = probe_values(record)
    per_probe = [m for m in ("flip", "tflip", "motionPenalty", "cvvdpJod") if m in metrics]
    empty += [f"{m} at {p}" for m in per_probe for p in PROBES if values.get((m, p)) is None]
    if empty:
        hint = " (run motion_jod.py on the set, or omit JOD)" if any("cvvdpJod" in e for e in empty) else ""
        raise BadSet(f"{where}: missing {', '.join(empty)}{hint}")


def load(folder: Path, techniques, omit_jod: bool = False) -> dict:
    folder = Path(folder)
    manifest = read_json(folder / "manifest.json")
    if manifest.get("complete") is not True:
        raise BadSet(f'{folder}: the manifest does not say "complete": true')
    device = manifest.get("device")
    if not device or not manifest.get("engine"):
        raise BadSet(f"{folder}: the manifest names no device or no engine commit")
    metrics = tuple(m for m in METRICS if not (omit_jod and m == "cvvdpJod"))
    runs = []
    for run in ("run1", "run2"):
        files = sorted(folder.glob(f"{run}/quality-motion-baseline/*/*.json"))
        records = {}
        for path in files:
            record = read_json(path)
            name = record.get("technique")
            if name in records:
                raise BadSet(f"{folder}/{run}: two results for {name} (two adapters?)")
            if record.get("device") != device:
                raise BadSet(f"{path} ran on '{record.get('device')}', the manifest says '{device}'")
            check(f"{run}/{name}", record, metrics)
            records[name] = record
        if set(records) != set(techniques):
            missing, extra = set(techniques) - set(records), set(records) - set(techniques)
            raise BadSet(f"{folder}/{run}: missing {sorted(missing)}, unknown {sorted(extra)}")
        runs.append(records)
    return {"folder": folder, "manifest": manifest, "device": device, "metrics": metrics,
            "run1": runs[0], "run2": runs[1]}


def floors(s: dict) -> dict:
    """Largest |run1 - run2| of each score over the techniques."""
    return {m: max(abs(s["run1"][t][m] - s["run2"][t][m]) for t in s["run1"]) for m in s["metrics"]}


def probe_floors(s: dict) -> dict:
    """The same for single probes, which spread more than the four-probe means."""
    out = {}
    for t in s["run1"]:
        a, b = probe_values(s["run1"][t]), probe_values(s["run2"][t])
        for (metric, probe), value in a.items():
            if metric in s["metrics"]:
                out[metric] = max(out.get(metric, 0.0), abs(value - b[metric, probe]))
    return out


def fmt(metric: str, value) -> str:
    if value is None:
        return "--"
    return f"{value:.{2 if metric in ('cvvdpJod', 'psnr') else 4}f}"


def ranking(records: dict, metric: str, floor: float) -> str:
    """Best first; '~' joins neighbours that differ by no more than the floor."""
    order = sorted(records, key=lambda t: records[t][metric], reverse=metric in HIGHER_IS_BETTER)
    text = order[0]
    for a, b in zip(order, order[1:]):
        text += (" ~ " if abs(records[a][metric] - records[b][metric]) <= floor else " > ") + b
    return text


def summary(s: dict, old: dict, reflections: bool = True) -> str:
    new, floor = s["run1"], floors(s)
    lines = [f"Motion set {s['folder']}",
             f"  adapter {s['device']}, engine {s['manifest']['engine'][:12]}; old = committed engine "
             "baseline (RX 9070 XT, capture fault #642); new = run1; floor = largest |run1 - run2|"]
    for m in s["metrics"]:
        lines += ["", f"== {NAMES[m]} ({'higher' if m in HIGHER_IS_BETTER else 'lower'} is better), "
                      f"floor {fmt(m, floor[m])}",
                  f"  {'technique':<20}{'old':>9}{'new':>9}{'new-old':>9}{'run2':>9}"]
        for t in sorted(new):
            o = old.get(t, {}).get(m)
            delta = "--" if o is None else ("+" if new[t][m] >= o else "") + fmt(m, new[t][m] - o)
            lines.append(f"  {t:<20}{fmt(m, o):>9}{fmt(m, new[t][m]):>9}{delta:>9}{fmt(m, s['run2'][t][m]):>9}")
        lines.append("  ranking: " + ranking(new, m, floor[m]))
        pairs = list(itertools.combinations(sorted(new), 2))
        inside = [(a, b) for a, b in pairs if abs(new[a][m] - new[b][m]) <= floor[m]]
        lines.append(f"  pairs within the floor, no difference to claim ({len(inside)} of {len(pairs)}): "
                     + (", ".join(f"{a}/{b}" for a, b in inside) or "none"))
        flipped = []
        for a, b in pairs:
            oa, ob = old.get(a, {}).get(m), old.get(b, {}).get(m)
            if oa is None or ob is None or (oa - ob) * (new[a][m] - new[b][m]) >= 0:
                continue
            gap = abs(new[a][m] - new[b][m])
            flipped.append(f"{a}/{b} {'ABOVE' if gap > floor[m] else 'within'} floor ({fmt(m, gap)})")
        lines.append("  order reversed against old: " + (", ".join(flipped) or "none"))
    per_probe = probe_floors(s)
    lines += ["", "Single-probe floors (per-probe table, reversal and parked macros): "
              + ", ".join(f"{NAMES[m]} {fmt(m, v)}" for m, v in per_probe.items())]
    if reflections:
        lines += ["", *reflection_lines(s)]
    return "\n".join(lines)


def reflection_lines(s: dict) -> list:
    """The a-trous pair of RG2 #126. Not an input of any generated table: ch.4 types these numbers."""
    lines = ["== Reflection a-trous pair (all-RT, 0 or 3 iterations; not in the generated tables)"]
    for run in ("run1", "run2"):
        path = s["folder"] / run / "reflection_denoise_results.json"
        if not path.exists():
            return lines + [f"  {run}: no reflection_denoise_results.json"]
        data = read_json(path)
        arms = {"0": data["iterations"]["0"], "3": data["iterations"]["3"], "0 again": data["repeatOfFirstArm"],
                "quality-motion all-rt": s[run]["all-rt"]}
        for label, arm in arms.items():
            lines.append(f"  {run} {label:<22}" + "  ".join(
                f"{NAMES[m]} {fmt(m, arm.get(m))}" for m in ("flip", "psnr", "ssim", "tflip")))
    return lines
