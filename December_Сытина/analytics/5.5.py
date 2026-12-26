from sales import items
from statistics import correlation
discount = [float(i["discount_percent"]) for i in items]
pairs = [int(i["quantity"]) for i in items]
print(f"{correlation(discount,pairs):.3f}")
