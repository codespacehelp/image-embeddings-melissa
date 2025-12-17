import os
import requests
from dotenv import load_dotenv
from urllib.parse import urlparse
import json
import re

load_dotenv()

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DB_ID = os.getenv("NOTION_DB_ID")
NOTION_VERSION = "2022-06-28"
DEFAULT_PAGE_SIZE = 100

HEADERS = {
    "Authorization": f"Bearer {NOTION_API_KEY}",
    "Notion-Version": NOTION_VERSION,
    "Content-Type": "application/json",
}


def fetch_notion_object(object_id, page_size=DEFAULT_PAGE_SIZE):
    url = f"https://api.notion.com/v1/blocks/{object_id}"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        return response.json()
    else:
        print(f"Error fetching Notion object: {response.status_code}")
        return None


def main():
    notion_object = fetch_notion_object(NOTION_DB_ID)
    if notion_object:
        with open("notion_object.json", "w") as f:
            json.dump(notion_object, f, indent=4)
        print("Notion object saved to notion_object.json")
    else:
        print("Failed to fetch Notion object.")


if __name__ == "__main__":
    main()
