from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    page = browser.new_page()

    page.goto("https://ladder7.in/about")
    page.wait_for_load_state("networkidle")

    text = page.locator("body").inner_text()

    with open("ladder7_about.txt", "w", encoding="utf-8") as file:
        file.write(text)

    print("Data saved to ladder7_about.txt")

    browser.close()