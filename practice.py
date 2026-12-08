import sqlite3

con = sqlite3.connect("crm.db")
sql = """
SELECT clients.name, tasks.title, tasks.actual
FROM tasks
JOIN clients ON clients.id = tasks.client_id
"""
for row in con.execute(sql):
    print(row)
con.close()
