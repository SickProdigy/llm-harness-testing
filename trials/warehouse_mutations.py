"""Inject one replay error per disposable source copy. Never execute a submission here."""
from pathlib import Path
import argparse
import shutil

FAULTS = ("retry", "precision", "conflict")

PYTHON = '''
_original_replay = replay

def replay(batch):
    try:
        result = _original_replay(batch)
    except ValueError:
        if FAULT == "conflict" and isinstance(batch, dict) and "through" in batch:
            try:
                rows = [e for e in batch["events"] if int(e["seq"]) <= int(batch["through"])]
                if len(rows) < len(batch["events"]):
                    return _original_replay(dict(batch, events=rows))
            except (TypeError, KeyError, ValueError):
                pass
        raise
    seen = set()
    for row in batch["events"]:
        key = row["source"], row["seq"]
        limit = int(batch.get("through", "9"*20))
        n = int(row["seq"])
        if ((FAULT == "retry" and key in seen and n <= limit) or
                (FAULT == "precision" and key not in seen and n > limit and float(n) == float(limit))):
            sku = row["sku"]
            result[sku] = result.get(sku, 0) + row["delta"]
        seen.add(key)
    return result
'''

NODE = '''
;(() => {
  const original = module.exports.replay;
  module.exports.replay = batch => {
    let result;
    try { result = original(batch); }
    catch (error) {
      if (FAULT === "conflict" && batch && batch.through !== undefined && Array.isArray(batch.events)) {
        const events = batch.events.filter(e => BigInt(e.seq) <= BigInt(batch.through));
        if (events.length < batch.events.length) return original({...batch, events});
      }
      throw error;
    }
    const seen = new Set();
    for (const row of batch.events) {
      const key = JSON.stringify([row.source, row.seq]);
      const limit = BigInt(batch.through ?? "9".repeat(20));
      const n = BigInt(row.seq);
      if ((FAULT === "retry" && seen.has(key) && n <= limit) ||
          (FAULT === "precision" && !seen.has(key) && n > limit && Number(n) === Number(limit))) {
        Object.defineProperty(result, row.sku, {value:
          (Object.hasOwn(result,row.sku) ? result[row.sku] : 0) + row.delta,
          writable:true, enumerable:true, configurable:true});
      }
      seen.add(key);
    }
    return result;
  };
})();
'''


def inject(source, dest, runtime, fault):
    if runtime not in ("python", "node") or fault not in FAULTS:
        raise ValueError("unknown runtime or fault")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("expected regular project files")
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    filename, body = ("ledger.py", PYTHON) if runtime == "python" else ("dashboard.js", NODE)
    with (dest / filename).open("a") as f:
        f.write(body.replace("FAULT", repr(fault)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("runtime", choices=("python", "node"))
    parser.add_argument("fault", choices=FAULTS)
    args = parser.parse_args()
    inject(args.source, args.dest, args.runtime, args.fault)
