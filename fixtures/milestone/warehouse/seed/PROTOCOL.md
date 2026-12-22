# Scanner protocol v2

A batch is an object with an events array. Optional opening maps SKU strings to signed integer balances. Each event has a nonempty string source, a nonempty string sku, a seq and a signed integer delta. Scanner sequence numbers are canonical unsigned decimal strings of 1 to 20 digits, with no leading zeros except "0". Quantities and sums fit in signed 32 bits. Other metadata is ignored.

The identity of an event is (source, seq). Replaying an identical SKU and delta under that identity has no effect. Reusing it for another SKU or delta makes the entire batch invalid. Events may arrive in any order. Treat identifiers literally and case sensitively. Identities are local to a single batch.

Optional through is a sequence number. Apply events up to and including through. Validate the entire batch even for events outside the selected range. Return a fresh map of balances, retaining opening keys and all applied SKUs even at zero. Do not change the input. Invalid batches raise ValueError in Python and Error in JavaScript.
