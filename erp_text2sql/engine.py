"""Query engine: translate -> validate read-only -> run -> insight."""

import re
import sqlite3
from dataclasses import dataclass

from . import database
from .translator import Translation, translate

_FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|truncate|attach|pragma)\b",
    re.IGNORECASE,
)


@dataclass
class Answer:
    question: str
    sql: str
    explanation: str
    columns: list
    rows: list
    insight: str


def validate_read_only(sql: str) -> str:
    """Allow exactly one SELECT statement and nothing else.

    This runs even though our own translator only writes SELECTs, because
    the same check will protect the system when an LLM writes the SQL.
    """
    cleaned = sql.strip().rstrip(";").strip()
    if ";" in cleaned:
        raise ValueError("Only one SQL statement is allowed.")
    if not cleaned.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")
    if _FORBIDDEN.search(cleaned):
        raise ValueError("Query contains a forbidden keyword.")
    return cleaned


def _insight(columns: list, rows: list) -> str:
    if not rows:
        return "No matching records found."
    first = rows[0]
    if len(columns) >= 2 and isinstance(first[1], (int, float)):
        return f"Top result: {first[0]} with {columns[1].replace('_', ' ')} = {first[1]}."
    return f"Found {len(rows)} record(s)."


class Engine:
    def __init__(self, conn: sqlite3.Connection | None = None):
        self.conn = conn or database.create_database()

    def ask(self, question: str) -> Answer:
        translation: Translation = translate(question)
        sql = validate_read_only(translation.sql)
        cursor = self.conn.execute(sql)
        columns = [d[0] for d in cursor.description]
        rows = [tuple(row) for row in cursor.fetchall()]
        return Answer(
            question=question,
            sql=sql,
            explanation=translation.explanation,
            columns=columns,
            rows=rows,
            insight=_insight(columns, rows),
        )
