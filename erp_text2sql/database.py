"""Sample ERP database (SQLite, Python standard library only).

Four small modules of a typical ERP:
  - students + marks        (education ERP)
  - attendance              (education / HR)
  - employees + performance (HR ERP)
  - products + production   (manufacturing / inventory ERP)

The data is sample data created for this project so anyone can run it
without a real company database.
"""

import sqlite3

SCHEMA = """
CREATE TABLE students (
    student_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    year INTEGER NOT NULL
);
CREATE TABLE marks (
    student_id INTEGER NOT NULL REFERENCES students(student_id),
    subject TEXT NOT NULL,
    score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100)
);
CREATE TABLE attendance (
    student_id INTEGER NOT NULL REFERENCES students(student_id),
    attendance_percent REAL NOT NULL CHECK (attendance_percent BETWEEN 0 AND 100)
);
CREATE TABLE branches (
    branch_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL
);
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    role TEXT NOT NULL,
    branch_id INTEGER NOT NULL REFERENCES branches(branch_id)
);
CREATE TABLE employee_attendance (
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    month TEXT NOT NULL,
    working_days INTEGER NOT NULL,
    days_present INTEGER NOT NULL,
    late_days INTEGER NOT NULL
);
CREATE TABLE employee_output (
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    month TEXT NOT NULL,
    units_output INTEGER NOT NULL,
    revenue_generated INTEGER NOT NULL
);
CREATE TABLE branch_financials (
    branch_id INTEGER NOT NULL REFERENCES branches(branch_id),
    month TEXT NOT NULL,
    revenue INTEGER NOT NULL,
    expenses INTEGER NOT NULL
);
CREATE TABLE performance (
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    quarter TEXT NOT NULL,
    rating REAL NOT NULL CHECK (rating BETWEEN 0 AND 5),
    tasks_completed INTEGER NOT NULL
);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    cost_price INTEGER NOT NULL,
    selling_price INTEGER NOT NULL
);
CREATE TABLE production (
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    month TEXT NOT NULL,
    units_produced INTEGER NOT NULL,
    units_sold INTEGER NOT NULL,
    defects INTEGER NOT NULL
);
"""

STUDENTS = [
    (1, "Ananya Rao", "AI & DS", 4),
    (2, "Arjun Kumar", "AI & DS", 4),
    (3, "Divya Nair", "CSE", 3),
    (4, "Karthik Raja", "CSE", 4),
    (5, "Meera Joseph", "ECE", 3),
    (6, "Rahul Verma", "ECE", 4),
    (7, "Sneha Pillai", "AI & DS", 3),
    (8, "Vikram Singh", "Mechanical", 4),
    (9, "Priya Sharma", "CSE", 3),
    (10, "Mohammed Faiz", "Mechanical", 3),
]

MARKS = [
    (1, "Machine Learning", 94), (1, "SQL", 91), (1, "Python", 89),
    (2, "Machine Learning", 78), (2, "SQL", 85), (2, "Python", 80),
    (3, "Machine Learning", 88), (3, "SQL", 92), (3, "Python", 90),
    (4, "Machine Learning", 65), (4, "SQL", 70), (4, "Python", 72),
    (5, "Machine Learning", 82), (5, "SQL", 76), (5, "Python", 79),
    (6, "Machine Learning", 58), (6, "SQL", 64), (6, "Python", 61),
    (7, "Machine Learning", 96), (7, "SQL", 94), (7, "Python", 92),
    (8, "Machine Learning", 71), (8, "SQL", 68), (8, "Python", 74),
    (9, "Machine Learning", 90), (9, "SQL", 88), (9, "Python", 93),
    (10, "Machine Learning", 55), (10, "SQL", 60), (10, "Python", 57),
]

ATTENDANCE = [
    (1, 96.0), (2, 88.5), (3, 92.0), (4, 74.0), (5, 85.5),
    (6, 68.0), (7, 98.0), (8, 80.0), (9, 94.5), (10, 62.5),
]

EMPLOYEES = [
    (1, "Lakshmi Menon", "Data", "Data Analyst", 1),
    (2, "Rohan Gupta", "Data", "Data Engineer", 1),
    (3, "Sara Thomas", "Sales", "Sales Executive", 2),
    (4, "Imran Sheikh", "Sales", "Sales Manager", 2),
    (5, "Kavitha Reddy", "Operations", "Operations Lead", 3),
    (6, "Nikhil Bose", "Operations", "QA Engineer", 3),
    (7, "Aisha Khan", "Data", "AI Engineer", 1),
    (8, "Deepak Yadav", "Support", "Support Engineer", 2),
]

PERFORMANCE = [
    (1, "2026-Q3", 4.6, 142), (2, "2026-Q3", 4.2, 128),
    (3, "2026-Q3", 3.9, 96), (4, "2026-Q3", 4.4, 110),
    (5, "2026-Q3", 4.8, 165), (6, "2026-Q3", 4.0, 121),
    (7, "2026-Q3", 4.9, 158), (8, "2026-Q3", 3.7, 134),
]

PRODUCTS = [
    (1, "Smart Sensor X1", "Electronics", 1800, 2600),
    (2, "Industrial Motor M5", "Machinery", 14500, 19800),
    (3, "ERP Dashboard License", "Software", 6000, 15000),
    (4, "Solar Panel S200", "Energy", 9200, 12400),
    (5, "Robotic Arm R2", "Machinery", 85000, 118000),
]

PRODUCTION = [
    (1, "2026-10", 5200, 4980, 42),
    (2, "2026-10", 1400, 1325, 18),
    (3, "2026-10", 860, 845, 3),
    (4, "2026-10", 3100, 2875, 25),
    (5, "2026-10", 420, 398, 6),
]


BRANCHES = [
    (1, "Chennai HQ", "Chennai"),
    (2, "Dubai Branch", "Dubai"),
    (3, "Sharjah Branch", "Sharjah"),
    (4, "Bengaluru Branch", "Bengaluru"),
]

EMPLOYEE_ATTENDANCE = [
    (1, "2026-10", 22, 22, 0), (2, "2026-10", 22, 20, 2),
    (3, "2026-10", 22, 19, 3), (4, "2026-10", 22, 21, 1),
    (5, "2026-10", 22, 22, 0), (6, "2026-10", 22, 18, 4),
    (7, "2026-10", 22, 21, 0), (8, "2026-10", 22, 17, 5),
]

EMPLOYEE_OUTPUT = [
    (1, "2026-10", 142, 850000), (2, "2026-10", 128, 760000),
    (3, "2026-10", 96, 1240000), (4, "2026-10", 110, 1580000),
    (5, "2026-10", 165, 690000), (6, "2026-10", 121, 540000),
    (7, "2026-10", 158, 980000), (8, "2026-10", 134, 430000),
]

BRANCH_FINANCIALS = [
    (1, "2026-10", 4850000, 3120000),
    (2, "2026-10", 6920000, 4380000),
    (3, "2026-10", 2740000, 1960000),
    (4, "2026-10", 3580000, 2410000),
]


def create_database(path: str = ":memory:") -> sqlite3.Connection:
    """Create the sample ERP database and return an open connection."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO students VALUES (?, ?, ?, ?)", STUDENTS)
    conn.executemany("INSERT INTO marks VALUES (?, ?, ?)", MARKS)
    conn.executemany("INSERT INTO attendance VALUES (?, ?)", ATTENDANCE)
    conn.executemany("INSERT INTO branches VALUES (?, ?, ?)", BRANCHES)
    conn.executemany("INSERT INTO employees VALUES (?, ?, ?, ?, ?)", EMPLOYEES)
    conn.executemany("INSERT INTO employee_attendance VALUES (?, ?, ?, ?, ?)", EMPLOYEE_ATTENDANCE)
    conn.executemany("INSERT INTO employee_output VALUES (?, ?, ?, ?)", EMPLOYEE_OUTPUT)
    conn.executemany("INSERT INTO branch_financials VALUES (?, ?, ?, ?)", BRANCH_FINANCIALS)
    conn.executemany("INSERT INTO performance VALUES (?, ?, ?, ?)", PERFORMANCE)
    conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", PRODUCTS)
    conn.executemany("INSERT INTO production VALUES (?, ?, ?, ?, ?)", PRODUCTION)
    conn.commit()
    return conn


SCHEMA_DESCRIPTION = """Tables:
  students(student_id, name, department, year)
  marks(student_id, subject, score)
  attendance(student_id, attendance_percent)
  branches(branch_id, name, city)
  employees(employee_id, name, department, role, branch_id)
  employee_attendance(employee_id, month, working_days, days_present, late_days)
  employee_output(employee_id, month, units_output, revenue_generated)
  branch_financials(branch_id, month, revenue, expenses)
  performance(employee_id, quarter, rating, tasks_completed)
  products(product_id, name, category, cost_price, selling_price)
  production(product_id, month, units_produced, units_sold, defects)"""
