from catalog import parse_lines, price


def shipping(subtotal):
    return 499 if subtotal < 5000 else 0


def quote(order):
    items = sum(price(sku, qty) for sku, qty in parse_lines(order))
    freight = shipping(items)
    return {"items": items, "freight": freight, "total": items + freight,
            "lines": len(order["lines"])}
