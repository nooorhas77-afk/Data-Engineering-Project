import unittest
import pandas as pd

from transformation import transform_data


class TestTransformation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Run the transformation once before the tests."""
        cls.data = transform_data()

    def test_data_is_not_empty(self):
        """Check that the final dataset is not empty."""
        self.assertFalse(self.data.empty)

    def test_no_duplicate_orders(self):
        """Check that order IDs are unique."""
        if "order_id" in self.data.columns:
            self.assertEqual(
                self.data["order_id"].duplicated().sum(),
                0
            )

    def test_no_missing_customer_ids(self):
        """Check that customer IDs have no missing values."""
        if "customer_id" in self.data.columns:
            self.assertEqual(
                self.data["customer_id"].isna().sum(),
                0
            )

    def test_no_missing_product_ids(self):
        """Check that product IDs have no missing values."""
        if "product_id" in self.data.columns:
            self.assertEqual(
                self.data["product_id"].isna().sum(),
                0
            )

    def test_no_missing_order_dates(self):
        """Check that order dates have no missing values."""
        if "order_date" in self.data.columns:
            self.assertEqual(
                self.data["order_date"].isna().sum(),
                0
            )

    def test_no_missing_total_amount(self):
        """Check that total amounts have no missing values."""
        if "total_amount" in self.data.columns:
            self.assertEqual(
                self.data["total_amount"].isna().sum(),
                0
            )

    def test_is_dataframe(self):
        """Check that the final result is a Pandas DataFrame."""
        self.assertIsInstance(self.data, pd.DataFrame)


if __name__ == "__main__":
    unittest.main()