# Dispatch billing

The fulfillment worker imports invoice.quote(order). A second team ships preview.js as a standalone CommonJS module exposing quote(order) and a Node CLI. Neither runtime can depend on the other. billing.py and preview.js each accept one JSON object on stdin and write one JSON object to stdout. Invalid orders exit 2 with just "invalid order" on stderr. Imported functions raise ValueError or Error.

Orders contain a nonempty lines array of objects with sku and qty. Ignore unrelated metadata. Each quantity is an integer from 1 to 1,000,000,000. Assume at most 100 lines. Prices in cents are per unit. The wholesale threshold is per SKU per order. SKU matching is case sensitive. Standard shipping costs 499 cents below 5000 merchandise cents and is free otherwise. Output fields are items (merchandise cents), freight, total and lines (original row count).

Run python3 -m unittest discover -v from the project root. Add tests to test_project.py. Preserve the existing checks. Change only existing project files. Use standard libraries only. Publish a single linked fork PR and send its review URL. Revisions go to that PR.
