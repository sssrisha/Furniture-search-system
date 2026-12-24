import pandas as pd


def load_products():
    return pd.read_csv("data/product.csv", sep="\t")


def product_text(row):
    name = "" if pd.isna(row["product_name"]) else str(row["product_name"])
    description = "" if pd.isna(row["product_description"]) else str(row["product_description"])
    return name + " " + description
