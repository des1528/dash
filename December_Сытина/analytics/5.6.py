from sales import items,read
category = {m["model_id"]:m["category"] for m in read("Shoe_models")}
pairs = {}
for i in items:
    key = category[i["model_id"]]
    pairs[key] = pairs.get(key,0)+int(i["quantity"])
print(max(pairs,key=pairs.get))
