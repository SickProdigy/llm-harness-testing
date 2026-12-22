function label(v) {
  if (typeof v !== "string" || !v.length) throw Error("label");
  return v;
}

function sequence(v) {
  if (typeof v !== "string" || !/^(0|[1-9][0-9]{0,19})$/.test(v)) throw Error("sequence");
  return v;
}

function units(v) {
  if (!Number.isInteger(v)) throw Error("quantity");
  return v;
}

function record(v) {
  if (v === null || typeof v !== "object" || Array.isArray(v)) throw Error("record");
  return v;
}

function unpack(batch) {
  if (!Array.isArray(record(batch).events)) throw Error("events");
  const stock = new Map();
  if (Object.hasOwn(batch, "opening")) {
    for (const [key, value] of Object.entries(record(batch.opening))) {
      stock.set(label(key), units(value));
    }
  }
  const limit = Object.hasOwn(batch, "through") ? sequence(batch.through) : undefined;
  const rows = batch.events.map(row => {
    const {source, seq, sku, delta} = record(row);
    return {source: label(source), seq: sequence(seq), sku: label(sku), delta: units(delta)};
  });
  return {stock, limit, rows};
}

module.exports = { unpack };
