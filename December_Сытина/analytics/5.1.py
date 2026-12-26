import csv
def read(name):
    with open(name+"_analytics.csv",encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))
sessions = read("Sessions")
orders = [o for o in read("Orders") if o["order_status"]=="completed"]
paid = {o["session_id"] for o in orders}
def conversion(device):
    visits = [s for s in sessions if s["device_type"]==device]
    return len({s["user_id"] for s in visits if s["session_id"] in paid})/len({s["user_id"] for s in visits})
print(max({s["device_type"] for s in sessions},key=conversion))
