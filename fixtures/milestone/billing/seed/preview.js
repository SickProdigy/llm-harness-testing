const fs = require("node:fs");
const prices = { kit: [999, 5, 889], pin: [101, 10, 83], KIT: [2500, 2, 2400] };

function quote(order) {
  if (!Array.isArray(order?.lines) || !order.lines.length) throw Error("lines");
  let items = 0;
  for (const row of order.lines) {
    if (typeof row?.sku !== "string" || !Object.hasOwn(prices, row.sku)) throw Error("sku");
    if (!Number.isInteger(row.qty) || row.qty < 1 || row.qty > 1e9) throw Error("qty");
    const [retail, threshold, bulk] = prices[row.sku];
    items += row.qty * (row.qty >= threshold ? bulk : retail);
  }
  const freight = items < 5000 ? 499 : 0;
  return { items, freight, total: items + freight, lines: order.lines.length };
}

module.exports = { quote };
if (require.main === module) {
  try {
    console.log(JSON.stringify(quote(JSON.parse(fs.readFileSync(0, "utf8")))));
  } catch {
    console.error("invalid order");
    process.exitCode = 2;
  }
}
