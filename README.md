# PayQuery

**Analytics for a buy-now-pay-later (BNPL) payments database.** PayQuery builds a realistic SQLite database for a small "pay in 4" company and answers the questions a risk or finance team asks every week: how much we sell, who pays late, and how much money is overdue.

> Status: database and hand-written SQL reports work. Next step: ask questions in plain English and let an LLM write the SQL.

All data is **fictitious** and generated with a fixed seed, so every run gives the same numbers.

## The data model

```mermaid
erDiagram
    customers ||--o{ orders : places
    merchants ||--o{ orders : sells
    orders ||--|{ installments : "paid in 4"
    customers {
        int customer_id
        text country
        date signup_date
        int credit_limit_cents
    }
    merchants {
        int merchant_id
        text name
        text category
    }
    orders {
        int order_id
        date order_date
        int amount_cents
    }
    installments {
        int installment_number
        date due_date
        date paid_date
        text status
    }
```

- Each order is paid in **4 installments, every 14 days**. The first one is charged at checkout.
- An installment is `paid_on_time`, `paid_late`, `overdue` (due date passed, not paid) or `scheduled` (not due yet).
- Money is stored as **integer cents** to avoid floating point errors.

Full schema: [`src/payquery/schema.sql`](src/payquery/schema.sql).

## Business questions answered with SQL

| Report | SQL concepts |
| --- | --- |
| Orders and GMV per month | `GROUP BY`, `strftime`, aggregates |
| Late payment rate by due month | `CASE WHEN`, conditional counts |
| Top 5 merchants by GMV | `JOIN`, `ORDER BY`, `LIMIT` |
| Overdue money by country | multi-table `JOIN`, `COUNT(DISTINCT)` |
| Repeat customers and lateness | `WITH` (CTEs) |

The queries live in [`src/payquery/queries/`](src/payquery/queries/).

## Run it locally

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

payquery init-db          # creates data/payquery.db with fictitious data
payquery report           # runs every business report
payquery report top_merchants_by_gmv
payquery sql "SELECT category, COUNT(*) FROM merchants GROUP BY category"
```

## Tests

```bash
pytest
ruff check .
```

The tests check that the generated data is consistent (installments add up to the order amount, statuses match payment dates) and that every report agrees with simple totals.

## License

MIT
