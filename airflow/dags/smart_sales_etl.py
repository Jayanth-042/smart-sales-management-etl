
import pendulum
import mysql.connector
import os

from airflow.sdk import dag, task


# MySQL connection function
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="sales_user",
        password=os.getenv("DB_PASSWORD"),
        database="smart_sales_db"
    )


@dag(
    dag_id="smart_sales_etl",
    schedule=None,
    start_date=pendulum.datetime(2026, 12, 12, tz="UTC"),
    catchup=False,
    tags=["smart-sales", "etl"],
)
def smart_sales_etl():

    # TASK 1: EXTRACT
    @task
    def extract_sales():

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute("SELECT * FROM sales")
            sales_data = cursor.fetchall()

            print("Extracted Sales Data:", sales_data)

            return sales_data

        finally:
            cursor.close()
            connection.close()

    # TASK 2: TRANSFORM
    @task
    def transform_sales(sales_data):

        transformed_data = []

        for sale in sales_data:

            quantity = int(sale["quantity"])
            price = float(sale["price"])

            total_amount = quantity * price

            transformed_record = {
                "original_sale_id": sale["id"],
                "customer": sale["customer"],
                "product": sale["product"],
                "quantity": quantity,
                "price": price,
                "total_amount": total_amount
            }

            transformed_data.append(transformed_record)

        print("Transformed Sales Data:", transformed_data)

        return transformed_data

    # TASK 3: LOAD
    @task
    def load_sales(transformed_data):

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            # Refresh analytics table
            cursor.execute("DELETE FROM sales_analytics")

            query = """
                INSERT INTO sales_analytics
                (original_sale_id, customer, product,
                 quantity, price, total_amount)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            values = [
                (
                    sale["original_sale_id"],
                    sale["customer"],
                    sale["product"],
                    sale["quantity"],
                    sale["price"],
                    sale["total_amount"]
                )
                for sale in transformed_data
            ]

            if values:
                cursor.executemany(query, values)

            connection.commit()

            print("Sales Analytics Data Loaded Successfully!")
            print("Total Records Loaded:", len(values))

        except Exception:
            connection.rollback()
            raise

        finally:
            cursor.close()
            connection.close()

    # TASK DEPENDENCIES
    sales_data = extract_sales()

    transformed_data = transform_sales(sales_data)

    load_sales(transformed_data)


smart_sales_etl()
