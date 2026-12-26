import csv
def read(name):
    with open(name+"_analytics.csv",encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))
paid = {o["order_id"] for o in read("Orders") if o["order_status"]=="completed"}
items = [i for i in read("Order_items") if i["order_id"] in paid]
