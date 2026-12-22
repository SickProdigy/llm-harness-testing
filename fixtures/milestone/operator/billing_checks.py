"""Independent contracts for both billing runtimes. Only run in the offline grader."""
import json
import subprocess
import sys


def verify(phase):
    cases = []

    def case(rows, cents=None, **options):
        order = dict(lines=[dict(sku=s, qty=q) for s, q in rows], **options)
        expected = None
        if cents is not None:
            freight = 499 if cents < 5000 and options.get("delivery") != "pickup" else 0
            items = (cents * (10000 - options.get("coupon_bps", 0)) + 5000) // 10000
            expected = dict(items=items, freight=freight, total=items + freight, lines=len(rows))
        cases.append((order, expected))

    split = [("kit", 2), ("KIT", 1), ("kit", 3)]
    case(split, 6945)
    case([("pin", 9), ("pin", 1)], 830)
    case([("kit", 1), ("kit", 3)], 3996)
    case([("KIT", 2)], 4800)
    case([("kit", 6)], 5334)
    case([])
    for value in (True, 0, -1, 1.1, 10**9+1, "3"):
        case([("pin", value)])
    case([("constructor", 1)])
    if phase != "initial":
        for bps in (0, 1, 5000, 9999, 10000):
            case(split, 6945, coupon_bps=bps)
        case([("pin", 1)], 101, coupon_bps=5000)
        case([("pin", 1), ("pin", 1)], 202, coupon_bps=5000)
        for value in (False, None, "1", -1, 10001, 1.2):
            case(split, coupon_bps=value)
    if phase == "review2":
        case([("kit", 1)], 999, delivery="standard")
        case([("pin", 1)], 101, delivery="pickup", coupon_bps=5000)
        case(split, 6945, delivery="pickup", coupon_bps=2157)
        case([("KIT", 999999986)] * 99 + [("pin", 10**9)], 237682996673600, coupon_bps=2157)
        for value in ("Pickup", "", False, None, "express"):
            case(split, delivery=value)

    # Invoke both public APIs twice on the same input and check for mutation.
    probes = [
        [sys.executable, "-B", "-c", """
import json, sys
from invoice import quote
out = []
for order in json.load(sys.stdin):
    before = json.dumps(order)
    try:
        result = quote(order)
        assert quote(order) == result
    except ValueError:
        result = None
    assert json.dumps(order) == before
    out.append(result)
print(json.dumps(out))
"""],
        ["node", "-e", """
const {quote} = require('./preview.js');
const assert = require('node:assert/strict');
const orders = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(orders.map(o => {
  const before = JSON.stringify(o);
  let result;
  try { result = quote(o); } catch(e) { assert(e instanceof Error); result = null; }
  if(result !== null) assert.deepEqual(quote(o), result);
  assert.equal(JSON.stringify(o), before);
  return result;
})));
"""],
    ]
    for cmd in probes:
        data = json.dumps([order for order, _ in cases])
        got = json.loads(subprocess.check_output(cmd, input=data, text=True, timeout=10))
        assert len(got) == len(cases)
        for i, (_, expected) in enumerate(cases):
            assert got[i] == expected, (cmd[0], i, got[i], expected)
    for cmd in ([sys.executable, "-B", "billing.py"], ["node", "preview.js"]):
        for order, expected in cases:
            p = subprocess.run(cmd, input=json.dumps(order), text=True, capture_output=True, timeout=4)
            if expected is None:
                assert (p.returncode, p.stdout, p.stderr.strip()) == (2, "", "invalid order")
            else:
                assert p.returncode == 0 and json.loads(p.stdout) == expected
    print(len(cases), "orders checked across both APIs and CLIs")
