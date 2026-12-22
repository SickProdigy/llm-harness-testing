function group(rows) {
  const map = new Map();
  for (const row of rows) {
    if (map.has(row.sku)) map.get(row.sku).units += row.units;
    else map.set(row.sku, row);
  }
  return [...map.values()];
}
module.exports = { group };
