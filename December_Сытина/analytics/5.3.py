import csv
with open("Sessions_analytics.csv",encoding="utf-8-sig") as file:
    sessions = sorted(csv.DictReader(file),key=lambda s:s["session_start"])
first = {}
february = set()
for s in sessions:
    if s["session_start"].startswith("2026-01"):
        first.setdefault(s["user_id"],s["traffic_source"])
    if s["session_start"].startswith("2026-02"):
        february.add(s["user_id"])
def retention(channel):
    users = {u for u in first if first[u]==channel}
    return len(users & february)/len(users)
print(max(set(first.values()),key=retention))
