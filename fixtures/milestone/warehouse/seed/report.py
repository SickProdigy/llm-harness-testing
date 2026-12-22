import csv
from io import StringIO
from ledger import replay


def export(stock):
    out = StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["sku", "units"])
    writer.writerows(sorted(stock.items()))
    return out.getvalue()


def audit(batch):
    stock = replay(batch)
    return {"total": sum(stock.values()),
            "shortages": sorted(k for k, n in stock.items() if n < 0),
            "csv": export(stock)}
