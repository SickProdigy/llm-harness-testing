# (retail cents, minimum units, wholesale cents)
PRICES = {"kit": (999, 5, 889), "pin": (101, 10, 83), "KIT": (2500, 2, 2400)}


def parse_lines(order):
    if not isinstance(order, dict) or not isinstance(order.get("lines"), list) or not order["lines"]:
        raise ValueError("lines")
    for row in order["lines"]:
        if not isinstance(row, dict) or not isinstance(row.get("sku"), str) or row["sku"] not in PRICES:
            raise ValueError("sku")
        qty = row.get("qty")
        if type(qty) is not int or not 1 <= qty <= 10**9:
            raise ValueError("qty")
        yield row["sku"], qty


def price(sku, qty):
    retail, threshold, bulk = PRICES[sku]
    return qty * (bulk if qty >= threshold else retail)
