
import sqlite3
import time
import statistics
import csv
import os

DB = "data/shop_large.db"

QUERIES = {
    "query_1": """
        SELECT category, SUM(price * quantity) AS revenue
        FROM sales_large
        WHERE status = 'paid'
          AND date >= '2025-07-01'
        GROUP BY category
        ORDER BY revenue DESC
    """,

    "query_2": """
        SELECT category, SUM(price * quantity) AS revenue
        FROM sales_large
        WHERE status = 'paid'
          AND date >= '2025-08-01'
          AND date < '2025-08-08'
        GROUP BY category
        ORDER BY revenue DESC
    """
}


def execute_query(con, query):
    start = time.perf_counter()
    result = con.execute(query).fetchall()
    elapsed = time.perf_counter() - start
    return result, elapsed


def benchmark(con, query, name, stage):
    times = []
    expected_result = None

    for i in range(5):
        result, elapsed = execute_query(con, query)

        if expected_result is None:
            expected_result = result
        elif result != expected_result:
            raise ValueError("Результаты запросов не совпадают!")

        times.append(elapsed)

    median = statistics.median(times)

    print(f"\n{name} — {stage}")
    print("Измерения:", times)
    print("Медиана:", median)

    return times, median, expected_result


def main():
    with sqlite3.connect(DB) as con:

        results = []

        for name, query in QUERIES.items():
            times, median, result = benchmark(
                con, query, name, "До индекса"
            )

            plan = con.execute(
                "EXPLAIN QUERY PLAN " + query
            ).fetchall()

            results.append({
                "query": name,
                "stage": "before",
                "times": times,
                "median": median,
                "plan": plan
            })

        # Создаём составной индекс
        con.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_sales_status_date
            ON sales_large(status, date)
        """)

        con.commit()

        for name, query in QUERIES.items():
            times, median, result = benchmark(
                con, query, name, "После индекса"
            )

            plan = con.execute(
                "EXPLAIN QUERY PLAN " + query
            ).fetchall()

            results.append({
                "query": name,
                "stage": "after",
                "times": times,
                "median": median,
                "plan": plan
            })

        # Сохраняем результаты
        with open(
            "benchmark_results.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow([
                "query", "stage",
                "run1", "run2", "run3",
                "run4", "run5", "median"
            ])

            for item in results:
                writer.writerow([
                    item["query"],
                    item["stage"],
                    *item["times"],
                    item["median"]
                ])

        # Сохраняем планы
        with open(
            "query_plans.txt",
            "w",
            encoding="utf-8"
        ) as file:
            for item in results:
                file.write(
                    f"\n{item['query']} — {item['stage']}\n"
                )
                for row in item["plan"]:
                    file.write(str(row) + "\n")

        size = os.path.getsize(DB) / (1024 * 1024)

        print("\nРазмер базы:", round(size, 2), "МБ")
        print("Результаты сохранены!")


if __name__ == "__main__":
    main()
