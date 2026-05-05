import pandas as pd
import pymysql


df = pd.read_csv("visits_2024.csv")

connection = pymysql.connect(
    host="localhost",
    user="root",
    password="habiba",   
    database="pits"
)

cursor = connection.cursor()

for _, row in df.iterrows():
    sql = """
    INSERT INTO Visit (animal_id, doctor_id, visit_date, diagnosis, treatment_notes, total_cost)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (
    int(row["animal_id"]),
    int(row["doctor_id"]),
    pd.to_datetime(row["visit_date"]).strftime("%Y-%m-%d"),
    row["diagnosis"],
    row["treatment_notes"],
    float(row["total_cost"])
))

connection.commit()
cursor.close()
connection.close()

print(" Data inserted successfully")