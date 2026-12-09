import os
from playwright.sync_api import sync_playwright

AUTH_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "auth.json"
)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto("http://192.168.1.12/som/query_sm.aspx")

    input("Log into the website in the browser. Once logged in, press Enter here...")

    context.storage_state(path=AUTH_FILE)

    print("Login session saved successfully!")
    browser.close()
