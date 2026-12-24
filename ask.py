"""Command-line interface.

Usage:
    python3 ask.py "Who are the top 5 students by average marks?"
    python3 ask.py            # interactive mode
"""

import sys

from erp_text2sql.engine import Engine
from erp_text2sql.translator import EXAMPLES, UnsupportedQuestion


def show(engine: Engine, question: str) -> None:
    try:
        answer = engine.ask(question)
    except UnsupportedQuestion as exc:
        print(exc)
        return
    print(f"\nSQL: {answer.sql}")
    print(f"How it works: {answer.explanation}\n")
    print(" | ".join(answer.columns))
    print("-" * 60)
    for row in answer.rows:
        print(" | ".join(str(value) for value in row))
    print(f"\nInsight: {answer.insight}")


def main() -> None:
    engine = Engine()
    if len(sys.argv) > 1:
        show(engine, " ".join(sys.argv[1:]))
        return
    print("ERP Text-to-SQL. Ask a question, or type 'examples' / 'quit'.")
    while True:
        try:
            question = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question.lower() in {"quit", "exit"}:
            break
        if question.lower() == "examples":
            print("\n- " + "\n- ".join(EXAMPLES))
            continue
        if question:
            show(engine, question)


if __name__ == "__main__":
    main()
