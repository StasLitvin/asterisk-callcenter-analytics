import os
import mysql.connector as mysql
from dotenv import load_dotenv

load_dotenv()
import datetime
from datetime import timedelta

HOST = os.getenv("MYSQL_HOST", "")

DATABASE = "database"

USER = os.getenv("MYSQL_USER", "")

PASSWORD = os.getenv("MYSQL_PASSWORD", "")

def cdr_table(p):
    db_connection = mysql.connect(host=HOST, user=USER, password=PASSWORD, port=3306, database="asteriskcdrdb")
    cursor = db_connection.cursor()

    query = f'''SELECT uniqueid, calldate, src, dst, duration, billsec, disposition, linkedid  FROM cdr WHERE calldate > '{p}' '''
    cursor.execute(query)
    d = list(cursor)
    cursor.close()
    return d

def cel_table(p):
    db_connection = mysql.connect(host=HOST, user=USER, password=PASSWORD, port=3306, database="asteriskcdrdb")
    cursor = db_connection.cursor()
    query = f'''SELECT linkedid FROM cel WHERE eventtime > '{p}' AND (eventtype = 'BLINDTRANSFER' or eventtype = 'ATTENDEDTRANSFER') '''
    cursor.execute(query)
    d = []
    for i in cursor:
        d.append(i[0])
    return d
