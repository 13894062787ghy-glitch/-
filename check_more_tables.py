import sqlite3

conn = sqlite3.connect('management.db')
cur = conn.cursor()

print("=== training_records ===")
cur.execute("PRAGMA table_info(training_records)")
for col in cur.fetchall():
    print(f"  {col[1]} ({col[2]})")

print("\n=== performance_appraisals ===")
cur.execute("PRAGMA table_info(performance_appraisals)")
for col in cur.fetchall():
    print(f"  {col[1]} ({col[2]})")

print("\n=== asset_maintenance ===")
cur.execute("PRAGMA table_info(asset_maintenance)")
for col in cur.fetchall():
    print(f"  {col[1]} ({col[2]})")

conn.close()
