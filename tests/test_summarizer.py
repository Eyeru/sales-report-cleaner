import pandas as pd

from app.summarizer import (
     sales_by_product,
     sales_by_month,
     top_customers,
     generate_summaries,
     )


def test_sales_by_product():
    df = pd.DataFrame({
        "Product": ["Laptop", "Mouse", "Laptop", "Keyboard"],
        "Total Sales": [2000, 150, 1000, 300],
    })

    result = sales_by_product(df)

    assert result["Product"].tolist() == [
        "Laptop",
        "Keyboard",
        "Mouse",
    ]

    assert result["Total Sales"].tolist() == [
        3000,
        300,
        150,
    ]


def test_sales_by_month():
    df = pd.DataFrame({
        "Date": pd.to_datetime([
            "2026-03-10",
            "2026-01-15",
            "2026-02-20",
            "2026-01-25",
        ]),
        "Total Sales": [500, 200, 300, 400],
    })

    result = sales_by_month(df)

    assert result["Month"].astype(str).tolist() == [
        "2026-01",
        "2026-02",
        "2026-03",
    ]

    assert result["Total Sales"].tolist() == [
        600,
        300,
        500,
    ]


def test_top_customers():
    df = pd.DataFrame({
        "Customer": [
            "John",
            "Jane",
            "Peter",
            "John",
            "Mary",
        ],
        "Total Sales": [1000, 800, 600, 500, 300],
    })

    result = top_customers(df, n=3)

    assert result["Customer"].tolist() == [
        "John",
        "Jane",
        "Peter",
    ]

    assert result["Total Sales"].tolist() == [
        1500,
        800,
        600,
    ]


def test_generate_summaries():
    df = pd.DataFrame({
        "Product": ["Laptop", "Mouse", "Laptop"],
        "Date": pd.to_datetime([
            "2026-01-10",
            "2026-02-15",
            "2026-01-20",
        ]),
        "Customer": ["John", "Jane", "John"],
        "Total Sales": [2000, 300, 1000],
    })

    result = generate_summaries(df)

    assert set(result.keys()) == {
        "sales_by_product",
        "sales_by_month",
        "top_customers",
    }

    assert result["sales_by_product"]["Total Sales"].tolist() == [
        3000,
        300,
    ]

    assert result["sales_by_month"]["Total Sales"].tolist() == [
        3000,
        300,
    ]

    assert result["top_customers"]["Customer"].tolist() == [
        "John",
        "Jane",
    ]
