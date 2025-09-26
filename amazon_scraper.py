import time
import random
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

SEARCH_KEYWORD = "laptop"
MAX_PAGES = 3   

print("⚙ Setting up Chrome options...")
ua = UserAgent()
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_experimental_option("detach", True)  # ✅ keeps Chrome open
options.add_argument(f"user-agent={ua.random}")   # random browser identity

print("🚀 Starting Chrome browser...")
driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)
print("✅ Chrome started successfully!")

url = f"https://www.amazon.in/s?k={SEARCH_KEYWORD}"
print(f"🌍 Opening URL: {url}")
driver.get(url)

products = []

for page in range(MAX_PAGES):
    print(f"📄 Scraping page {page+1}/{MAX_PAGES}...")
    time.sleep(random.uniform(3, 6))  # wait like a human

    product_cards = driver.find_elements(By.XPATH, "//div[@data-component-type='s-search-result']")

    for product in product_cards:
        try:
            title = product.find_element(By.TAG_NAME, "h2").text
        except:
            title = ""

        try:
            price = product.find_element(By.CLASS_NAME, "a-price-whole").text
        except:
            price = ""

        try:
            rating = product.find_element(By.CSS_SELECTOR, "span.a-icon-alt").text
        except:
            rating = ""

        try:
            link = product.find_element(By.TAG_NAME, "a").get_attribute("href")
        except:
            link = ""

        products.append({
            "Title": title,
            "Price": price,
            "Rating": rating,
            "Link": link
        })
    try:
        next_button = driver.find_element(By.CSS_SELECTOR, "a.s-pagination-next")
        if "disabled" in next_button.get_attribute("class"):
            print("🚫 No more pages.")
            break
        next_button.click()
        print("➡ Moving to next page...")
    except:
        print("🚫 No next button or blocked by Amazon.")
        break
if products:
    df = pd.DataFrame(products)
    df.to_excel("amazon_products.xlsx", index=False)
    df.to_csv("amazon_products.csv", index=False)
    df.to_json("amazon_products.json", orient="records", indent=4)
    print(f"✅ Scraping complete! {len(products)} products saved to amazon_products.xlsx / .csv / .json")
else:
    print("⚠ No products scraped. Maybe Amazon blocked the request.")

choice = input("Do you want to close the browser? (y/n): ").strip().lower()
if choice == "y":
    driver.quit()
    print("🔒 Browser closed.")
else:
    print("🖥 Browser will stay open. Close it manually when done.")
