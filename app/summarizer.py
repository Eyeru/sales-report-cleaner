def sales_by_product(df):
    """
    1. Group records by Product.
    2. Calculate the sum of Total Sales.
    3. Sort products from highest to lowest sales.
    4. Return the resulting DataFrame.
    """
    sales_summary = (
        df.groupby("Product")["Total Sales"]
        .sum()
        .reset_index()
        .sort_values(by="Total Sales", ascending=False)
    )
    return sales_summary


def sales_by_month(df):
    """
    1. Group transactions by month using the Date column.
    2. Calculate total sales for each month.
    3. Sort months chronologically.
    4. Return a DataFrame with Month and Total Sales.
    """
    monthly_sales = df.copy()
    monthly_sales["Month"] = monthly_sales["Date"].dt.to_period("M")
    monthly_sales = (
        monthly_sales.groupby("Month")["Total Sales"]
        .sum()
        .reset_index()
        .sort_values(by="Month")
    )
    return monthly_sales


def top_customers(df, n=5):
    """
    1. Group transactions by Customer.
    2. Calculate total sales for each customer.
    3. Sort customers from highest to lowest sales.
    4. Return the top n customers.
    """
    customer_sales = (
        df.groupby("Customer")["Total Sales"]
        .sum()
        .reset_index()
        .sort_values(by="Total Sales", ascending=False)
    )
    return customer_sales.head(n)


def generate_summaries(df):
    """
    1. Generate summaries for sales by product, sales by month,
    and top customers.
    2. Return a dictionary containing the three summaries.
    """
    return {
        "sales_by_product": sales_by_product(df),
        "sales_by_month": sales_by_month(df),
        "top_customers": top_customers(df),
    }
