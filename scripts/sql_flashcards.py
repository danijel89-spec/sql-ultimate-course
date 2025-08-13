#!/usr/bin/env python3
"""Generate SQL flashcards as images.

Each flashcard has a front side containing the SQL keyword
and a back side containing its explanation and syntax.
The generated images mimic a simple Quizlet-style card.

Run this script to create PNG images for all cards in the
``flashcard_images`` directory.

Requires the Pillow library:
    pip install pillow
"""

from dataclasses import dataclass
from pathlib import Path
import textwrap
from PIL import Image, ImageDraw, ImageFont


@dataclass
class Flashcard:
    term: str
    explanation: str
    syntax: str


# card content: (term, explanation, syntax)
CARD_DATA = [
    ("EXCEPT", "Removes rows from the first query that also appear in the second.",
     "SELECT column FROM table1 EXCEPT SELECT column FROM table2;"),
    ("INTERSECT", "Returns common rows between two queries.",
     "SELECT column FROM table1 INTERSECT SELECT column FROM table2;"),
    ("UNION", "Combines and removes duplicates.",
     "SELECT column FROM table1 UNION SELECT column FROM table2;"),
    ("UNION ALL", "Combines all rows, including duplicates.",
     "SELECT column FROM table1 UNION ALL SELECT column FROM table2;"),
    ("COUNT", "Returns the number of rows.",
     "SELECT COUNT(*) FROM table;"),
    ("CONCAT", "Joins strings together.",
     "SELECT CONCAT(first_name, ' ', last_name) FROM employees;"),
    ("UPPER", "Converts text to uppercase.",
     "SELECT UPPER(name) FROM table;"),
    ("LOWER", "Converts text to lowercase.",
     "SELECT LOWER(name) FROM table;"),
    ("TRIM", "Removes spaces from both ends.",
     "SELECT TRIM(' text ');"),
    ("REPLACE", "Replaces part of a string.",
     "SELECT REPLACE('Hello World', 'World', 'SQL');"),
    ("LEN", "Returns string length (SQL Server).",
     "SELECT LEN(name) FROM table;"),
    ("LEFT", "Returns left N characters.",
     "SELECT LEFT(name, 3) FROM table;"),
    ("RIGHT", "Returns right N characters.",
     "SELECT RIGHT(name, 3) FROM table;"),
    ("SUBSTRING", "Returns part of a string.",
     "SELECT SUBSTRING(name, 2, 4) FROM table;"),
    ("LENGTH", "Gets string length (MySQL/others).",
     "SELECT LENGTH(name) FROM table;"),
    ("DAY", "Returns day of date.",
     "SELECT DAY(order_date) FROM orders;"),
    ("MONTH", "Returns month number.",
     "SELECT MONTH(order_date) FROM orders;"),
    ("YEAR", "Returns year number.",
     "SELECT YEAR(order_date) FROM orders;"),
    ("DATEPART", "Extracts specific part of date.",
     "SELECT DATEPART(week, order_date) FROM orders;"),
    ("DATENAME", "Returns part of date as string.",
     "SELECT DATENAME(month, order_date) FROM orders;"),
    ("DATETRUNC", "Truncates date to a specific part.",
     "SELECT DATETRUNC('month', order_date) FROM orders;"),
    ("EOMONTH", "Returns end of the month.",
     "SELECT EOMONTH(GETDATE());"),
    ("FORMAT", "Formats value as a string.",
     "SELECT FORMAT(order_date, 'yyyy-MM-dd') FROM orders;"),
    ("CONVERT", "Changes data type with formatting (SQL Server).",
     "SELECT CONVERT(VARCHAR, order_date, 23) FROM orders;"),
    ("CAST", "Changes data type.",
     "SELECT CAST(price AS INT) FROM products;"),
    ("DATEADD", "Adds to date.",
     "SELECT DATEADD(day, 7, order_date) FROM orders;"),
    ("DATEDIFF", "Difference between two dates.",
     "SELECT DATEDIFF(day, start_date, end_date);"),
    ("ISDATE", "Checks if value is a valid date.",
     "SELECT ISDATE('2025-01-01');"),
    ("DATESUB", "Subtracts from date (MySQL).",
     "SELECT DATE_SUB(NOW(), INTERVAL 7 DAY);"),
    ("ISNULL", "Replaces NULL with value.",
     "SELECT ISNULL(name, 'N/A') FROM table;"),
    ("COALESCE", "Returns the first non-null value.",
     "SELECT COALESCE(col1, col2, 'Default') FROM table;"),
    ("NULLIF", "Returns NULL if two expressions are equal.",
     "SELECT NULLIF(col1, col2) FROM table;"),
    ("VIEWS", "A virtual table based on a query.",
     "CREATE VIEW view_name AS SELECT col1 FROM table WHERE condition;"),
    ("CHECK", "Constraint to enforce specific rules.",
     "CREATE TABLE employees (age INT CHECK (age >= 18));"),
    ("INDEX", "Improves query performance.",
     "CREATE INDEX idx_name ON table (column);"),
    ("CROSS APPLY", "Executes a table-valued function or subquery for each row (SQL Server).",
     "SELECT a.*, b.*\nFROM TableA a\nCROSS APPLY (SELECT TOP 1 * FROM TableB WHERE TableB.id = a.id ORDER BY date DESC) b;"),
    ("OUTER APPLY", "Same as CROSS APPLY but returns all rows from the left table.",
     "SELECT a.*, b.*\nFROM TableA a\nOUTER APPLY (SELECT TOP 1 * FROM TableB WHERE TableB.id = a.id ORDER BY date DESC) b;"),
    ("WITH (CTE)", "Creates a temporary named result set for readability or recursion.",
     "WITH CTE AS (\n  SELECT name, salary FROM employees WHERE salary > 5000\n)\nSELECT * FROM CTE;"),
    ("RANK()", "Assigns rank to rows with gaps for ties.",
     "RANK() OVER (ORDER BY salary DESC)"),
    ("DENSE_RANK()", "Assigns rank without gaps for ties.",
     "DENSE_RANK() OVER (ORDER BY salary DESC)"),
    ("ROW_NUMBER()", "Assigns unique sequential numbers.",
     "ROW_NUMBER() OVER (ORDER BY salary DESC)"),
    ("RECURSIVE CTE", "Self-referencing CTE for hierarchical data.",
     "WITH RECURSIVE cte AS (\n  SELECT id, parent_id FROM table WHERE parent_id IS NULL\n  UNION ALL\n  SELECT t.id, t.parent_id\n  FROM table t\n  JOIN cte ON t.parent_id = cte.id\n)\nSELECT * FROM cte;"),
    ("GROUPING SETS", "Multiple groupings in one query.",
     "SELECT region, product, SUM(sales)\nFROM sales\nGROUP BY GROUPING SETS ((region, product), (region), ());"),
    ("ROLLUP", "Creates subtotals and grand totals.",
     "SELECT region, product, SUM(sales)\nFROM sales\nGROUP BY ROLLUP(region, product);"),
    ("CUBE", "All combinations of groupings.",
     "SELECT region, product, SUM(sales)\nFROM sales\nGROUP BY CUBE(region, product);"),
    ("PIVOT", "Turns row values into columns.",
     "SELECT *\nFROM (\n  SELECT month, sales FROM sales_table\n) src\nPIVOT (\n  SUM(sales) FOR month IN ([Jan], [Feb], [Mar])\n) p;"),
    ("UNPIVOT", "Turns columns into rows.",
     "SELECT col_name, value\nFROM table\nUNPIVOT (value FOR col_name IN ([Jan], [Feb], [Mar])) u;"),
    ("EXISTS", "Checks if subquery returns rows.",
     "SELECT name FROM employees e\nWHERE EXISTS (SELECT 1 FROM timesheets t WHERE t.employee_id = e.id);"),
    ("NOT EXISTS", "Checks if subquery returns no rows.",
     "SELECT name FROM employees e\nWHERE NOT EXISTS (SELECT 1 FROM timesheets t WHERE t.employee_id = e.id);"),
    ("LAG()", "Returns previous row value.",
     "LAG(sales) OVER (ORDER BY date)"),
    ("LEAD()", "Returns next row value.",
     "LEAD(sales) OVER (ORDER BY date)"),
    ("NTILE()", "Splits data into equal groups.",
     "NTILE(4) OVER (ORDER BY salary)"),
    ("CASE", "Conditional logic in queries.",
     "CASE \n  WHEN salary > 5000 THEN 'High'\n  ELSE 'Low'\nEND"),
    ("MERGE", "Performs insert/update/delete in one statement.",
     "MERGE target t\nUSING source s\nON t.id = s.id\nWHEN MATCHED THEN UPDATE SET t.col = s.col\nWHEN NOT MATCHED THEN INSERT (col) VALUES (s.col);"),
    ("JSON_VALUE()", "Extracts scalar value from JSON (SQL Server).",
     "SELECT JSON_VALUE(json_column, '$.property') FROM table;"),
    ("REGEXP_LIKE()", "Matches strings with regex.",
     "SELECT * FROM table WHERE REGEXP_LIKE(column, 'pattern');"),
    ("TABLESAMPLE", "Returns a random subset of rows.",
     "SELECT * FROM table TABLESAMPLE (10 PERCENT);"),
    ("EXPLAIN", "Shows execution plan for a query.",
     "EXPLAIN SELECT * FROM table;")
]


CARD_WIDTH = 800
CARD_HEIGHT = 400
FRONT_BG = (30, 144, 255)  # quizlet-like blue
BACK_BG = (255, 255, 255)
FRONT_COLOR = (255, 255, 255)
BACK_COLOR = (0, 0, 0)
MARGIN = 40


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    """Return a truetype font or the default if unavailable."""
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans" + ("-Bold" if bold else "") + ".ttf"
    if Path(path).exists():
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    """Wrap text to fit within max_width pixels."""
    draw = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        line = ""
        for word in words:
            test = f"{line} {word}".strip()
            if draw.textlength(test, font=font) <= max_width:
                line = test
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def create_flashcard_images(card: Flashcard, index: int, out_dir: Path) -> None:
    """Create front and back images for a flashcard."""
    term_font = _load_font(48, bold=True)
    body_font = _load_font(24)

    # front side
    front = Image.new("RGB", (CARD_WIDTH, CARD_HEIGHT), color=FRONT_BG)
    d_front = ImageDraw.Draw(front)
    w, h = d_front.textsize(card.term, font=term_font)
    d_front.text(((CARD_WIDTH - w) / 2, (CARD_HEIGHT - h) / 2), card.term,
                 font=term_font, fill=FRONT_COLOR)
    front_path = out_dir / f"{index:02d}_{card.term}_front.png"
    front.save(front_path)

    # back side
    back = Image.new("RGB", (CARD_WIDTH, CARD_HEIGHT), color=BACK_BG)
    d_back = ImageDraw.Draw(back)
    text = f"{card.explanation}\n\nSyntax: {card.syntax}"
    lines = _wrap_text(text, body_font, CARD_WIDTH - 2 * MARGIN)
    y = MARGIN
    for line in lines:
        d_back.text((MARGIN, y), line, font=body_font, fill=BACK_COLOR)
        y += body_font.getsize(line)[1] + 5
    back_path = out_dir / f"{index:02d}_{card.term}_back.png"
    back.save(back_path)


def generate_cards() -> None:
    """Generate all flashcard images."""
    out_dir = Path("flashcard_images")
    out_dir.mkdir(exist_ok=True)
    for i, (term, explanation, syntax) in enumerate(CARD_DATA, start=1):
        card = Flashcard(term, explanation, syntax)
        create_flashcard_images(card, i, out_dir)


if __name__ == "__main__":
    generate_cards()
