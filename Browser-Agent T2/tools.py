from browser import Browser
import re
from urllib.parse import quote_plus

browser = None


def get_browser():
    global browser
    if browser is None:
        browser = Browser()
    return browser


def open_google():
    b = get_browser()
    b.goto("https://www.google.com/ncr")


def search_google(query):
    b = get_browser()

    search_query = query.replace("flipkart", "").strip()
    flipkart_url = f"https://www.flipkart.com/search?q={quote_plus(search_query)}"

    b.goto(flipkart_url)


def click_first_result():
    # Not needed now because we directly open Flipkart search page
    pass


def get_budget(query):
    match = re.search(r"under\s?₹?\s?([0-9,]+)", query.lower())
    if match:
        return int(match.group(1).replace(",", ""))
    return None


def clean_price(price_text):
    return int(
        price_text
        .replace("₹", "")
        .replace(",", "")
        .strip()
    )


def extract_product_answer(query=""):
    b = get_browser()

    b.page.wait_for_load_state("domcontentloaded", timeout=60000)
    b.page.wait_for_timeout(8000)

    budget = get_budget(query)
    products = []

    cards = b.page.locator("div[data-id]").all()

    for card in cards:
        try:
            text = card.inner_text(timeout=3000)
        except:
            continue

        lines = [line.strip() for line in text.splitlines() if line.strip()]

        price_match = re.search(r"₹\s?[0-9,]+", text)
        if not price_match:
            continue

        price_text = price_match.group()
        price_value = clean_price(price_text)

        if price_value < 5000:
            continue

        if budget and price_value > budget:
            continue

        product_name = None

        for line in lines:
            lower = line.lower()

            if (
                len(line) > 20
                and "₹" not in line
                and "off" not in lower
                and "rating" not in lower
                and "review" not in lower
                and "warranty" not in lower
                and "delivery" not in lower
                and "emi" not in lower
            ):
                product_name = line
                break

        if not product_name:
            continue

        products.append({
            "product": product_name,
            "price": price_text,
            "price_value": price_value
        })

    if not products:
        return {
            "query": query,
            "recommended_product": "No matching product found",
            "price": None
        }

    if budget:
        best = max(products, key=lambda item: item["price_value"])
    else:
        best = products[0]

    return {
        "query": query,
        "recommended_product": best["product"],
        "price": best["price"]
    }