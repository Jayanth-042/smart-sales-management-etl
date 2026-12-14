
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os

app = Flask(__name__)
CORS(app)


# MySQL database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="sales_user",
        password=os.getenv("DB_PASSWORD"),
        database="smart_sales_db"
    )


@app.route("/")
def home():
    return "Smart Sales Management Backend is Running!"


# API 1: Save sales details into MySQL
@app.route("/api/sales", methods=["POST"])
def add_sale():

    data = request.get_json()

    customer = data["customer"]
    product = data["product"]
    quantity = int(data["quantity"])
    price = float(data["price"])

    total_amount = quantity * price

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO sales
            (customer, product, quantity, price, total_amount)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            customer,
            product,
            quantity,
            price,
            total_amount
        )

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "message": "Sale saved successfully in MySQL!",
            "customer": customer,
            "product": product,
            "quantity": quantity,
            "price": price,
            "total_amount": total_amount
        }), 201

    except mysql.connector.Error as error:
        return jsonify({"error": str(error)}), 500


# API 2: Get all sales records from MySQL
@app.route("/api/sales", methods=["GET"])
def get_sales():

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT id, customer, product, quantity,
                   price, total_amount
            FROM sales
            ORDER BY id DESC
        """

        cursor.execute(query)
        sales = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify(sales), 200

    except mysql.connector.Error as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(debug=True)
