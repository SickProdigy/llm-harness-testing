from validation import label, units


def allocate(stock, orders):
    """Fill complete orders in arrival order. Never reserve a partial order."""
    remaining = dict(stock)
    accepted = []
    waiting = []
    for order_id, demand in orders:
        for sku, qty in demand.items():
            if units(qty) <= 0:
                raise ValueError("invalid demand")
            label(sku)
        if any(remaining.get(k, 0) < n for k, n in demand.items()):
            waiting.append(order_id)
            continue
        for sku, qty in demand.items():
            remaining[sku] -= qty
        accepted.append(order_id)
    return accepted, waiting, remaining
