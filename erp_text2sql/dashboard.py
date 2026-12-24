"""Dashboard data: KPI cards and chart series computed with SQL."""

from .engine import Engine


def _rows(engine, question):
    answer = engine.ask(question)
    return [dict(zip(answer.columns, row)) for row in answer.rows]


def dashboard_data(engine: Engine) -> dict:
    branch_profit = _rows(engine, "Show profit by branch")
    product_profit = _rows(engine, "Which product gives the most profit?")
    attendance = _rows(engine, "Show employee attendance")
    output = _rows(engine, "Who has the highest employee output?")
    performance = _rows(engine, "Who are the top 5 employees by performance rating?")

    total_revenue = sum(r["revenue"] for r in branch_profit)
    total_profit = sum(r["profit"] for r in branch_profit)
    avg_attendance = round(
        sum(r["attendance_percent"] for r in attendance) / len(attendance), 1
    )
    top_performer = performance[0]["name"] if performance else "-"

    return {
        "kpis": [
            {"label": "Total Revenue", "value": f"₹{total_revenue:,}", "sub": "All branches, Oct 2026"},
            {"label": "Total Profit", "value": f"₹{total_profit:,}", "sub": "Revenue − expenses"},
            {"label": "Avg Employee Attendance", "value": f"{avg_attendance}%", "sub": "Oct 2026"},
            {"label": "Top Performer", "value": top_performer, "sub": "By performance rating"},
        ],
        "branch_profit": branch_profit,
        "product_profit": product_profit,
        "attendance": attendance,
        "output": output,
        "performance": performance,
    }
