import requests
from bs4 import BeautifulSoup

url = "https://example.com"
response = requests.get(url)

if response.status_code == 200:
    soup = BeautifulSoup(response.text, "html.parser")
    
    title_text = soup.h1.text
    link_url = soup.find("a")["href"]
    
    print("Main Title:", title_text)
    print("Link Destination:", link_url)
else:
    print("Failed to fetch page. Status code:", response.status_code)