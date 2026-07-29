# ==============================================================
# CodeAlpha Internship - Task 1
# Project: Amazon Review Analytics (BooksToScrape Dataset)
#
# Description:
# This script scrapes book information from BooksToScrape.
# It collects data from all 50 pages (~1000 books) and saves
# the dataset as a CSV file.
#
# Author: Rishika
# ==============================================================

# -----------------------------
# Import Required Libraries
# -----------------------------
import os
import logging
import requests
import pandas as pd
from bs4 import BeautifulSoup

# -----------------------------
# Configure Logging
# -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s : %(message)s"
)

# -----------------------------
# Constants
# -----------------------------
BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
TOTAL_PAGES = 50


# ==============================================================
# Function: Fetch HTML Page
# ==============================================================
def fetch_page(page_number):
    """
    Downloads the HTML content of one page.
    """

    url = BASE_URL.format(page_number)

    try:
        response = requests.get(url, timeout=10)
        response.encoding = "utf-8"
        response.raise_for_status()

        return BeautifulSoup(response.text, "html.parser")

    except requests.exceptions.RequestException as error:
        logging.error(f"Failed to fetch Page {page_number}")
        logging.error(error)
        return None


# ==============================================================
# Function: Extract Book Information
# ==============================================================
def extract_book_data(book):
    """
    Extract title, price, rating and availability
    from a single book.
    """

    title = book.h3.a["title"]

    price = (
        book.find("p", class_="price_color")
        .text
        .replace("£", "")
        .replace("Â", "")
        .strip()
    )

    price = float(price)

    rating = book.find(
        "p",
        class_="star-rating"
    )["class"][1]

    availability = (
        book.find(
            "p",
            class_="instock availability"
        )
        .text
        .strip()
    )

    return {
        "Title": title,
        "Price": price,
        "Rating": rating,
        "Availability": availability
    }


# ==============================================================
# Function: Scrape All Pages
# ==============================================================
def scrape_all_books():
    """
    Scrapes every page and stores all books.
    """

    all_books = []

    logging.info("Starting Web Scraping...")

    for page in range(1, TOTAL_PAGES + 1):

        logging.info(f"Scraping Page {page}/{TOTAL_PAGES}")

        soup = fetch_page(page)

        if soup is None:
            continue

        books = soup.find_all(
            "article",
            class_="product_pod"
        )

        for book in books:
            all_books.append(
                extract_book_data(book)
            )

        logging.info(
            f"Collected {len(all_books)} books so far."
        )

    logging.info("Web Scraping Completed Successfully.")

    return all_books


# ==============================================================
# Function: Save Dataset
# ==============================================================
def save_to_csv(data):
    """
    Saves scraped data into CSV file.
    """

    df = pd.DataFrame(data)

    # Create folder automatically if it doesn't exist
    output_folder = os.path.join("..", "data", "raw")
    os.makedirs(output_folder, exist_ok=True)

    output_file = os.path.join(output_folder, "books.csv")

    df.to_csv(output_file, index=False)

    logging.info("Dataset saved successfully.")

    print("\n========== DATASET SUMMARY ==========")
    print(df.head())

    print("\nDataset Shape :", df.shape)
    print("Total Books   :", len(df))
    print("Saved File    :", output_file)


# ==============================================================
# Main Function
# ==============================================================
def main():
    """
    Main execution function.
    """

    books = scrape_all_books()

    save_to_csv(books)

    logging.info("Task 1 Completed Successfully.")


# ==============================================================
# Program Starts Here
# ==============================================================
if __name__ == "__main__":
    main()