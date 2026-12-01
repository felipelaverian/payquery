# PayQuery

**Ask questions about a buy-now-pay-later (BNPL) payments database in plain English.** Claude writes the SQL, PayQuery runs it on SQLite and explains the result in two or three sentences.

```bash
payquery ask "Which merchant category has the highest share of late installments?"
```

All data is **fictitious** and generated with a fixed seed, so every run gives the same numbers.

## Why

Risk and finance teams ask the same kind of questions every week: how much we sell, who pays late, how much money is overdue. Most of them cannot write SQL, and every question waits in an analyst's queue. Text-to-SQL removes the queue.

## How it works

```mermaid
flowchart LR
    Q[Question] --> G[Claude writes SQL<br/>tool use, structured output]
    G --> DB[(SQLite)]
    DB --> A[Claude explains<br/>the result]
```

1. **Generate.** The model gets the database schema and business rules (money in cents, what "late" means) and must answer through a `submit_sql` tool, so the output is always structured.
2. **Run.** The query runs on SQLite.
3. **Explain.** A second call turns the result into a short answer using only the returned numbers.

> Next step: validate the generated SQL before running it.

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

Full schema: [`src/payquery/schema.sql`](src/payquery/schema.sql). Hand-written reports for the most common questions live in [`src/payquery/queries/`](src/payquery/queries/).

## Run it locally

Requires Python 3.10+ and an [Anthropic API key](https://console.anthropic.com/) for `ask`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env        # then add your ANTHROPIC_API_KEY

payquery init-db            # creates data/payquery.db with fictitious data
payquery report             # hand-written SQL reports, no API needed
payquery ask "How much money is overdue in each country?"
```

## Tests

```bash
pytest
ruff check .
```

The tests run without an API key: a fake client stands in for Claude. They cover the generated data, every SQL report and the question-to-answer flow.

## Project structure

```
payquery/
├── src/payquery/
│   ├── schema.sql       # tables and indexes
│   ├── seed.py          # fictitious, reproducible data
│   ├── db.py            # create the database and run queries
│   ├── queries/         # hand-written SQL reports
│   ├── llm.py           # Claude: question -> SQL, result -> answer
│   ├── assistant.py     # generate, run, explain
│   └── cli.py
└── tests/
```

## License

MIT
