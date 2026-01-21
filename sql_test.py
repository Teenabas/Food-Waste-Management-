
import sqlite3
import pandas as pd

# Connect to the database
conn = sqlite3.connect("food_waste.db")

query = """
SELECT r.city, r.name AS receiver_name, COUNT(c.claim_id) AS total_claims
FROM claims c
JOIN receivers r ON c.receiver_id = r.receiver_id
GROUP BY r.city, r.name
ORDER BY total_claims DESC
LIMIT 10;
"""


# Execute query
df = pd.read_sql(query, conn)
print(df)

