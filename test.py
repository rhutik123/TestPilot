import json

data = {
    "name": "Laptop",
    "price": 50000,
    "available": True
}

json_data = json.dumps(data)
result = json.loads(json_data)

print(type(json_data))
print(type(result))
print(result["price"])