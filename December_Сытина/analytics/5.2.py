import csv, statistics
from datetime import datetime
def first(name, field):
    times = {}
    with open(name+"_analytics.csv",encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if row.get("order_status","completed")=="completed":
                user = row["user_id"]
                time = datetime.fromisoformat(row[field])
                times[user] = min(time,times.get(user,time))
    return times
visits = first("Sessions","session_start")
minutes = [(t-visits[u]).total_seconds()/60 for u,t in first("Orders","order_datetime").items()]
print(f"{statistics.median(m for m in minutes if 0<=m<=10080):g}")
