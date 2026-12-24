
import pandas as pd
import re
from sklearn.model_selection import train_test_split

DATA_DIR = "data"

def load_products():
    return pd.read_csv(f"{DATA_DIR}/product.csv", sep="\t")

def load_queries():
    return pd.read_csv(f"{DATA_DIR}/query.csv", sep="\t")

def load_labels():
    return pd.read_csv(f"{DATA_DIR}/label.csv", sep="\t")

def product_text(row):
    name = row["product_name"] if pd.notna(row["product_name"]) else ""
    description = row["product_description"] if pd.notna(row["product_description"]) else ""
    return f"{name} {description}".strip()

def split_queries(queries):
    dev, test = train_test_split(
        queries,
        train_size=300,
        test_size=180,
        random_state=42
    )
    return dev.reset_index(drop=True), test.reset_index(drop=True)
