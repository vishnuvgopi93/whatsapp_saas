import sqlite3

conn = sqlite3.connect("whatsapp.db")

cursor = conn.cursor()

cursor.execute(
    "ALTER TABLE contacts ADD COLUMN country TEXT"
)

cursor.execute(
    "ALTER TABLE contacts ADD COLUMN timezone TEXT"
)

cursor.execute(
    "ALTER TABLE contacts ADD COLUMN currency TEXT"
)

cursor.execute(
    "ALTER TABLE contacts ADD COLUMN language TEXT"
)

cursor.execute(
    "ALTER TABLE contacts ADD COLUMN phone_country_code TEXT"
)
cursor.execute(
    "ALTER TABLE contacts ADD COLUMN email TEXT"
)
conn.commit()

conn.close()

print("Contacts table updated successfully")