import unittest
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "warehouse.db"


class TestWarehouse(unittest.TestCase):

    def setUp(self):
        self.assertTrue(DB_PATH.exists())
        self.conn = sqlite3.connect(DB_PATH)

    def tearDown(self):
        self.conn.close()

    # Test 1: Required tables exist
    def test_tables_exist(self):
        tables = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

        self.assertIn(("sales",), tables)
        self.assertIn(("visitors",), tables)

    # Test 2: Sales table is not empty
    def test_sales_records(self):
        count = self.conn.execute(
            "SELECT COUNT(*) FROM sales"
        ).fetchone()[0]

        self.assertGreater(count, 0)

    # Test 3: No duplicate orders
    def test_duplicate_orders(self):
        total, unique = self.conn.execute(
            "SELECT COUNT(*), COUNT(DISTINCT order_id) FROM sales"
        ).fetchone()

        self.assertEqual(total, unique)

    # Test 4: No duplicate visitors
    def test_duplicate_visitors(self):
        total, unique = self.conn.execute(
            "SELECT COUNT(*), COUNT(DISTINCT customer_id) FROM visitors"
        ).fetchone()

        self.assertEqual(total, unique)

    # Test 5: Sensitive columns are excluded
    def test_data_privacy(self):
        columns = [
            row[1] for row in
            self.conn.execute("PRAGMA table_info(sales)")
        ]

        for column in ["customer_name", "email", "credit_card"]:
            self.assertNotIn(column, columns)

    # Test 6: Revenue calculation
    def test_revenue(self):
        revenue = self.conn.execute(
            "SELECT SUM(total_amount) FROM sales"
        ).fetchone()[0]

        daily_revenue = self.conn.execute("""
            SELECT SUM(daily_total)
            FROM (
                SELECT SUM(total_amount) AS daily_total
                FROM sales
                GROUP BY DATE(order_date)
            )
        """).fetchone()[0]

        self.assertGreater(revenue, 0)
        self.assertAlmostEqual(revenue, daily_revenue, places=2)

    # Test 7: Conversion rate
    def test_conversion_rate(self):
        visitors = {
            row[0] for row in self.conn.execute(
                "SELECT customer_id FROM visitors"
            )
        }

        buyers = {
            row[0] for row in self.conn.execute(
                "SELECT customer_id FROM sales"
            )
        }

        self.assertGreater(len(visitors), 0)

        expected_rate = len(visitors & buyers) / len(visitors) * 100

        actual_rate = self.conn.execute("""
            SELECT 100.0 * COUNT(DISTINCT s.customer_id)
            / COUNT(DISTINCT v.customer_id)
            FROM visitors v
            LEFT JOIN sales s
            ON v.customer_id = s.customer_id
        """).fetchone()[0]

        self.assertAlmostEqual(actual_rate, expected_rate, places=2)
        self.assertTrue(0 <= actual_rate <= 100)


if __name__ == "__main__":
    unittest.main(verbosity=2)