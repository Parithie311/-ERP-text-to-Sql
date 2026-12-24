# ERP Text-to-SQL

Ask questions about an ERP system in plain English. The system converts
the question into SQL, runs it safely (read-only), and shows the result
with a short insight.

Covered ERP areas: student **marks** and **attendance**, plus an
industry ERP database: **employee performance**, **employee attendance**,
**employee output/revenue**, **branch profit**, and **product profit**.
The web UI is a dashboard with KPI cards and bar charts for branch
profit, product profit, employee attendance and employee output.

## Run it (no installs needed — Python 3 standard library only)

```bash
python3 ask.py "Who are the top 5 students by average marks?"
python3 ask.py            # interactive mode, type 'examples'
python3 app.py            # web UI at http://127.0.0.1:8000
python3 -m unittest discover -s tests
```

## How it works

```
Question ──> translator.py ──> engine.py ──> SQLite ERP database
             (English -> SQL)   (validate      (sample data)
                                 read-only,
                                 run, insight)
```

- `erp_text2sql/database.py` — sample ERP schema + data (students, marks,
  attendance, employees, performance, products, production).
- `erp_text2sql/translator.py` — rule-based English-to-SQL translator.
  Each rule is small and explainable.
- `erp_text2sql/engine.py` — validates the SQL is a single read-only
  SELECT, executes it, and builds a one-line insight.
- `ask.py` — command-line interface. `app.py` — web UI + JSON API
  (`/api/ask?q=...`).

## Example questions

- Who are the top 5 students by average marks?
- What is the average marks by department?
- Which students have attendance below 75 percent?
- Who are the top employees by performance rating?
- Which department has the best average performance?
- Which product sold the most units?
- Show units produced and defects by product
- How many students are in each department?
- Which branch made the most profit?
- Which product gives the most profit?
- Show employee attendance
- Who has the highest employee output?

## Design decisions (interview talking points)

1. **Rule-based first, LLM later.** The translator sits behind one
   function, `translate(question)`. An LLM translator can replace it
   without touching the engine, CLI, or web app — and the read-only
   validator in the engine protects the database either way.
2. **Safety by construction.** Only one SELECT statement can run;
   INSERT/UPDATE/DELETE/DROP and multiple statements are rejected
   before execution.
3. **Zero dependencies.** SQLite + `http.server` from the standard
   library, so it runs anywhere Python 3 runs.
4. **Explainability.** Every answer shows the generated SQL and a
   plain-English explanation of what the query does.

## Roadmap

- [ ] LLM translator (schema-aware prompt) behind the same interface
- [ ] Charts in the web UI
- [ ] Connect to a real ERP database (MySQL/PostgreSQL)
- [ ] Login + role-based access (who can ask what)
