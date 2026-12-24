import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.ebay_provider import EbayProvider


def test_mock_search():
    provider = EbayProvider(mock_mode=True)

    listings = provider.search_listings("Charizard")

    print(f"\nFound {len(listings)} listings.")

    for listing in listings:
        print(
            listing["title"],
            listing["price"]["value"],
            listing["price"]["currency"]
        )


if __name__ == "__main__":
    test_mock_search()
