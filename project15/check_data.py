
import pandas as pd
import sqlite3

with sqlite3.connect("data/shop_large.db") as con:

    total = con.execute(
        "SELECT COUNT(*) FROM sales_large"
    ).fetchone()[0]

    unique_ids = con.execute(
        "SELECT COUNT(DISTINCT sale_id) FROM sales_large"
    ).fetchone()[0]

    min_date, max_date = con.execute(
        "SELECT MIN(date), MAX(date) FROM sales_large"
    ).fetchone()

    print("Всего строк:", total)
    print("Уникальных ID:", unique_ids)
    print("Минимальная дата:", min_date)
    print("Максимальная дата:", max_date)

    assert total == 1_000_000
    assert unique_ids == 1_000_000

    print("Проверка пройдена!")
csv_data = pd.read_csv("data/sales_1m.csv")

csv_revenue = (
    csv_data.loc[csv_data["status"] == "paid", "price"]
    * csv_data.loc[csv_data["status"] == "paid", "quantity"]
).sum()

with sqlite3.connect("data/shop_large.db") as con:
    sql_revenue = con.execute("""
        SELECT SUM(price * quantity)
        FROM sales_large
        WHERE status = 'paid'
    """).fetchone()[0]

print("Выручка CSV:", csv_revenue)
print("Выручка SQL:", sql_revenue)

assert csv_revenue == sql_revenue