import urllib.request
import json

url = 'http://127.0.0.1:8000/api/product-pns?skip=0&limit=20'
req = urllib.request.Request(url)
req.add_header('Content-Type', 'application/json')

try:
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        print(f'Status Code: {response.status}')
        print(f'Total: {data.get("total", "N/A")}')
        print(f'Data count: {len(data.get("data", []))}')
        print(f'First item: {data.get("data", [{}])[0] if data.get("data") else "No data"}')
except Exception as e:
    print(f'Error: {e}')
