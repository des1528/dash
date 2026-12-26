from sales import items
from statistics import quantiles
totals = {}
for i in items:
    key = i["order_id"]
    totals[key] = totals.get(key,0)+float(i["item_total"])
q1,median,q3 = quantiles(totals.values(),method="inclusive")
limit = 1.5*(q3-q1)
print(sum(q1-limit<=v<=q3+limit for v in totals.values()))
