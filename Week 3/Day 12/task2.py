import requests

url = "https://httpbin.org/status/404"
response = requests.get(url)

print("Status Code:", response.status_code)
if response.status_code == 404:
    print("Error: The requested resource was not found (404).")
else:
    print("Request returned status:", response.status_code)