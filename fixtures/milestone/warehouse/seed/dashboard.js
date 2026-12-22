const { unpack } = require("./validation.js");

function replay(batch) {
  const {stock, limit, rows} = unpack(batch);
  for (const {source, seq, sku, delta} of rows) {
    if (limit === undefined || Number(seq) <= Number(limit)) {
      stock.set(sku, (stock.get(sku) || 0) + delta);
    }
  }
  return Object.fromEntries(stock);
}

module.exports = { replay };
