"""Run with:  python3 -m unittest discover -s tests"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from erp_text2sql.engine import Engine, validate_read_only
from erp_text2sql.translator import UnsupportedQuestion


class TestEngine(unittest.TestCase):
    def setUp(self):
        self.engine = Engine()

    def test_top_students(self):
        answer = self.engine.ask("Who are the top 3 students by average marks?")
        self.assertEqual(len(answer.rows), 3)
        self.assertEqual(answer.rows[0][0], "Sneha Pillai")

    def test_attendance_threshold(self):
        answer = self.engine.ask("Which students have attendance below 75 percent?")
        names = [row[0] for row in answer.rows]
        self.assertIn("Mohammed Faiz", names)
        self.assertNotIn("Sneha Pillai", names)

    def test_top_employee(self):
        answer = self.engine.ask("Who are the top employees by performance rating?")
        self.assertEqual(answer.rows[0][0], "Aisha Khan")

    def test_product_sales(self):
        answer = self.engine.ask("Which product sold the most units?")
        self.assertEqual(answer.rows[0][0], "Smart Sensor X1")

    def test_branch_profit(self):
        answer = self.engine.ask("Which branch made the most profit?")
        self.assertEqual(answer.rows[0][0], "Dubai Branch")

    def test_product_profit(self):
        answer = self.engine.ask("Which product gives the most profit?")
        self.assertEqual(answer.rows[0][0], "Robotic Arm R2")

    def test_employee_attendance(self):
        answer = self.engine.ask("Show employee attendance")
        self.assertEqual(answer.rows[0][5], 100.0)

    def test_employee_output(self):
        answer = self.engine.ask("Who has the highest employee output?")
        self.assertEqual(answer.rows[0][0], "Imran Sheikh")

    def test_unsupported_question(self):
        with self.assertRaises(UnsupportedQuestion):
            self.engine.ask("What is the weather today?")

    def test_read_only_validation(self):
        self.assertEqual(validate_read_only("SELECT 1;"), "SELECT 1")
        for bad in ["DELETE FROM students", "SELECT 1; DROP TABLE students",
                    "UPDATE students SET name='x'"]:
            with self.assertRaises(ValueError):
                validate_read_only(bad)


if __name__ == "__main__":
    unittest.main()
