# BigQuery SQL Analytics | Retail Sales

A personal portfolio sample using synthetic retail data. This is not a client production project. It demonstrates data modeling, GoogleSQL analytics and quality checks.

![Architecture](architecture.png)

## Business objective

Analyze completed sales, category revenue, customer spend, repeat purchases, product rankings, monthly growth and data quality. Revenue is INR, calculated as quantity × transaction unit price; cancelled and returned orders are excluded from completed revenue. One row represents one order with one product. The demo does not model multi-line baskets, refunds, tax or discounts separately.

## Data model

- `customers`: 6 synthetic customers; primary logical key `customer_id`.
- `products`: 6 synthetic products; logical key `product_id`.
- `orders`: 16 synthetic orders, January–March 2026; logical key `order_id`, references customer and product.
- BigQuery `orders` uses date partitioning and clustering on customer and product. These are illustrative design choices; this tiny dataset is not a performance benchmark.

## Run locally (no cloud account needed)

```bash
python run_local.py
python -m unittest discover -s tests -v
```

Python 3.10+ recommended. No external libraries needed. The 12 portable analytics queries run in SQLite with table-reference and string-cast translation. Results are in `example_output/`. This verifies sample logic, not actual BigQuery execution or NUMERIC precision at scale. Query 13 uses BigQuery-specific functions and is excluded locally.

## Expected sample results

| Metric | Value |
| --- | ---: |
| Input orders | 16 |
| Completed orders | 13 |
| Units sold | 20 |
| Completed revenue (INR) | 185,500 |
| Cancelled orders | 2 |
| Returned orders | 1 |
| Data quality issues | 0 |

## Deploy to BigQuery (optional; cloud commands not executed here)

Prerequisites: a Google Cloud project with BigQuery API, billing or suitable free-tier access, Google Cloud CLI (`bq`), and authorization to create datasets/tables, load data, and run jobs. Use your own sandbox project. The dataset is in US; change location consistently if required. Cloud resources may incur charges.

From a Bash shell / Cloud Shell, in the repository root:

```bash
export PROJECT_ID=your-project-id
python render_sql.py --project "$PROJECT_ID"
bq --project_id="$PROJECT_ID" --location=US query --use_legacy_sql=false < rendered_sql/00_create_tables.sql
for TABLE in customers products orders; do
  bq --project_id="$PROJECT_ID" --location=US load --replace --source_format=CSV --skip_leading_rows=1 "${PROJECT_ID}:retail_analytics.${TABLE}" "data/${TABLE}.csv" "schemas/${TABLE}.json" || exit 1
done
bq --project_id="$PROJECT_ID" --location=US query --use_legacy_sql=false < rendered_sql/01_sales_summary.sql
```

**Warning:** `--replace` overwrites rows in the three demo tables. Only use an isolated portfolio dataset. If using the BigQuery web editor, replace `PROJECT_ID` in the SQL and upload each CSV using the corresponding schema, skipping its header row. Run remaining query files individually. Query 13 demonstrates native BigQuery functions. Delete demo resources when no longer needed if you created them solely for this project.

## Query guide

| File | SQL concept |
| --- | --- |
| 01 | COUNT, SUM, WHERE |
| 02 | INNER JOIN, GROUP BY |
| 03 | LEFT JOIN, COALESCE |
| 04 | Monthly grouping |
| 05 | CTE, DENSE_RANK |
| 06 | SUM OVER running total |
| 07 | LAG, growth percentage |
| 08 | GROUP BY, HAVING |
| 09 | Order status aggregation |
| 10 | ROW_NUMBER |
| 11 | UNION ALL, data quality checks |
| 12 | Partition-friendly date filter |
| 13 | DATE_TRUNC, COUNTIF, SAFE_DIVIDE (BigQuery only) |

## Limitations

Synthetic data only; no cloud credentials, scheduled jobs, dashboard, or actual GCP deployment included. The growth query compares available months (the sample contains consecutive months). In real pipelines, a calendar table can fill missing months. Data quality checks are illustrative, not a full production contract.
