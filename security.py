
import pandas as pd
import hashlib
import logging
from pathlib import Path


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    filename=BASE_DIR / "security.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# 1. Hash Email Addresses
# --------------------------------------------------

def hash_email(email):

    if pd.isna(email):
        return None

    email = str(email).strip().lower()

    hashed_email = hashlib.sha256(
        email.encode("utf-8")
    ).hexdigest()

    return hashed_email


# --------------------------------------------------
# 2. Mask Credit Card Numbers
# --------------------------------------------------


def mask_credit_card(card):

    import re

    if pd.isna(card):
        return None

    card = str(card).strip()

    # Handle missing values
    if card.upper() in ["N/A", "NA", "NONE", ""]:
        return card

    # Handle TEST-CARD format
    match = re.fullmatch(r"TEST-CARD-(\d{4})", card)

    if match:
        return "TEST-CARD-****"

    # Handle numeric card values
    clean_card = card.replace(" ", "").replace("-", "")

    if clean_card.isdigit():
        if len(clean_card) <= 4:
            return "*" * len(clean_card)

        return "*" * (len(clean_card) - 4) + clean_card[-4:]

    raise ValueError("Unrecognized credit card format")



# --------------------------------------------------
# 3. Apply Security to Dataset
# --------------------------------------------------

def secure_data(df):

    secured_df = df.copy()

    required_columns = ["email", "credit_card"]

    for column in required_columns:
        if column not in secured_df.columns:
            raise ValueError(
                f"Missing required security column: {column}"
            )

    # Hash email addresses
    secured_df["email"] = secured_df["email"].apply(
        hash_email
    )

    # Mask credit card numbers
    secured_df["credit_card"] = secured_df["credit_card"].apply(
        mask_credit_card
    )

    logging.info(
        "Email hashing and credit card masking completed"
    )

    return secured_df


# --------------------------------------------------
# Run Security Module
# --------------------------------------------------

if __name__ == "__main__":
    print("MAIN TEST STARTED")

    sample_data = pd.DataFrame({
        "email": [
            "customer@gmail.com",
            "user@yahoo.com"
        ],
        "credit_card": [
            "4532123456789012",
            "1234567890123456"
        ]
    })

    secured_data = secure_data(sample_data)

    print("\nSecured Data:")
    print(secured_data)

    print("\nSecurity process completed successfully!")