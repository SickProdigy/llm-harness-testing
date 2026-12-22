from validation import unpack


def replay(batch):
    stock, limit, rows = unpack(batch)
    for source, seq, sku, delta in rows:
        if limit is None or seq <= limit:
            stock[sku] = stock.get(sku, 0) + delta
    return stock
