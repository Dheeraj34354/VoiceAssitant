import requests
from bs4 import BeautifulSoup

# URL of BBC News
url = "https://www.bbc.com/news"

# Send GET request to the website
response = requests.get(url)
response.raise_for_status()  # Raise an error if request fails

# Parse HTML content
soup = BeautifulSoup(response.text, "html.parser")

# Find headlines (BBC uses <h3> tags for headlines)
headlines = soup.find_all("h3")

print("\n===== Top BBC News Headlines =====\n")
for i, headline in enumerate(headlines[:10], start=1):
    print(f"{i}. {headline.get_text(strip=True)}")
