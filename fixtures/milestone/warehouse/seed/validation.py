import re


def number(value):
    if not isinstance(value, str) or not re.fullmatch(r"0|[1-9][0-9]{0,19}", value):
        raise ValueError("sequence")
    return value


def label(value):
    if not isinstance(value, str) or not value:
        raise ValueError("label")
    return value


def units(value):
    if type(value) is not int:
        raise ValueError("quantity")
    return value


def unpack(batch):
    if not isinstance(batch, dict) or not isinstance(batch.get("events"), list):
        raise ValueError("events")
    opening = batch.get("opening", {})
    if not isinstance(opening, dict):
        raise ValueError("opening")
    stock = {label(k): units(v) for k, v in opening.items()}
    limit = number(batch["through"]) if "through" in batch else None
    rows = []
    for event in batch["events"]:
        if not isinstance(event, dict):
            raise ValueError("event")
        rows.append((label(event.get("source")), number(event.get("seq")),
                     label(event.get("sku")), units(event.get("delta"))))
    return stock, limit, rows
