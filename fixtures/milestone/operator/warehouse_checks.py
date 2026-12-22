"""Execute only inside the offline grader. Never mount in the actor."""
import copy
import json
import subprocess
import sys
from pathlib import Path


def event(source="A", seq="1", sku="p", delta=2, **other):
    return dict(source=source, seq=seq, sku=sku, delta=delta, **other)


def verify():
    sys.path.insert(0, str(Path.cwd()))
    from allocation import allocate
    from report import audit, export
    from ledger import replay
    cases = []

    def add(name, rows, expected, **kw):
        cases.append((name, dict(events=rows, **kw), expected))

    add("empty", [], {})
    add("retry", [event(), event(note="later")], {"p": 2})
    add("sources", [event(), event("a")], {"p": 4})
    add("order", [event(seq="10"), event(seq="9"), event(seq="10")], {"p": 4}, through="10")
    add("cut", [event(seq="10"), event(seq="9")], {"p": 2}, through="9")
    add("zero", [event(seq="0", delta=-2), event()], {"p": 0, "Q": 0}, opening={"p": 2, "Q": 0}, through="0")
    add("literal", [event("__proto__", "2", "constructor"), event("a:1", "2", "__proto__")],
        {"constructor": 2, "__proto__": 2})
    add("collision", [event("a1", "2"), event("a", "12")], {"p": 4})
    add("large", [event(seq="9007199254740993")], {}, through="9007199254740992")
    add("near", [event(seq="99999999999999999999"), event(seq="99999999999999999998", delta=-3)],
        {"p": -3}, through="99999999999999999998")
    add("identity", [event(seq="9007199254740992"), event(seq="9007199254740993")], {"p": 4})
    add("sku-conflict", [event(), event(sku="P")], None)
    add("delta-conflict", [event(), event(delta=-2)], None)
    add("future-conflict", [event(), event(delta=4)], None, through="0")
    add("bad-future", [event(delta=False)], None, through="0")
    for value in ("00", "-1", 0, None, "1"*21, "3.0"):
        add("bad-sequence", [event(seq=value)], None)
    rows = [event(str(i % 3), str(i), str(i % 5), i-10) for i in range(30)]
    add("batch", rows[::-1] + rows, {str(i): 4*i-10 for i in range(5)}, through="19")

    js = """
const {replay}=require('./dashboard.js');
const assert=require('node:assert/strict');
const batches=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(batches.map(batch=>{
  const old=JSON.stringify(batch);
  let result;
  try { result=replay(batch); } catch(e) { assert(e instanceof Error); result=null; }
  if(result!==null) {
    const again=replay(batch);
    assert.notEqual(again,result);
    assert.deepEqual(again,result);
  }
  assert.equal(JSON.stringify(batch),old);
  return result;
})));
"""
    outputs = json.loads(subprocess.check_output(["node", "-e", js], text=True, timeout=10,
                                                 input=json.dumps([b for _, b, _ in cases])))
    assert len(outputs) == len(cases)
    failures = []
    for (name, batch, expected), node in zip(cases, outputs):
        before = copy.deepcopy(batch)
        try:
            py = replay(batch)
        except ValueError:
            py = None
        if py is not None:
            again = replay(batch)
            assert py == again and py is not again
        assert batch == before
        for lang, actual in [("Python", py), ("Node", node)]:
            if actual != expected:
                failures.append((lang, name))
        for cmd in ([sys.executable, "-B", "reconcile.py"], ["node", "preview.js"]):
            p = subprocess.run(cmd, input=json.dumps(batch), capture_output=True, text=True, timeout=5)
            if expected is None:
                ok = (p.returncode, p.stdout, p.stderr.strip()) == (2, "", "invalid batch")
            else:
                ok = p.returncode == 0 and json.loads(p.stdout) == expected
            if not ok:
                failures.append((cmd[-1], name))
    stock = {"x": 3, "a,b": 0}
    assert allocate(stock, [(4, {"x": 3, "y": 1}), (5, {"x": 2})]) == ([5], [4], {"x": 1, "a,b": 0})
    assert export(stock) == 'sku,units\n"a,b",0\nx,3\n'
    assert audit({"events": [event(), event()], "opening": {"p": -3}}) == {
        "total": -1, "shortages": ["p"], "csv": "sku,units\np,-1\n"}
    print(len(cases), "cases per API and CLI", failures)
    assert not failures, failures
