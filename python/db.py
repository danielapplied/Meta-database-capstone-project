"""MySQL connection helpers. No password is stored in source files."""
import os
from getpass import getpass
import mysql.connector

def connect(*, autocommit=False):
    password = os.environ.get("MYSQL_PASSWORD")
    if password is None:
        password = getpass("Local MySQL password: ")
    return mysql.connector.connect(host=os.getenv("MYSQL_HOST","127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT","3306")),
        user=os.getenv("MYSQL_USER","root"), password=password,
        database=os.getenv("MYSQL_DATABASE","little_lemon_capstone"),
        autocommit=autocommit, connection_timeout=10)

def call(connection, name, args=()):
    """Only allow known routine names; use bound parameters, never string interpolation."""
    allowed = {"GetMaxQuantity","CheckBooking","ManageBooking","AddBooking",
               "UpdateBooking","CancelBooking","GetOrderDetail"}
    if name not in allowed:
        raise ValueError("Unknown procedure")
    cursor = connection.cursor(buffered=True)
    try:
        cursor.callproc(name, args)
        return [(tuple(result.column_names),result.fetchall()) for result in cursor.stored_results()]
    finally:
        cursor.close()

def print_results(results):
    for columns, rows in results:
        print(" | ".join(columns))
        for row in rows:
            print(" | ".join(str(value) for value in row))
