import mysql.connector
import pymysql


database = pymysql.connect(
    host="localhost",
    user="root",
    password="2270125452",
)

cursorObject = database.cursor()


cursorObject.execute("CREATE DATABASE IF NOT EXISTS dcrm")

print("All Done!")

