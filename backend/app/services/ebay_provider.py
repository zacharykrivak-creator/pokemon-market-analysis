
import json
from pathlib import Path


class EbayProvider:
    def __init__(self, mock_mode=True):
        self.mock_mode = mock_mode

        # Project root is two levels above this file:
        # backend/app/services/ebay_provider.py
        self.project_root = Path(__file__).resolve().parents[3]

        self.mock_file = (
            self.project_root
            / "data"
            / "sample_data"
            / "ebay_browse_mock.json"
        )

    def search_listings(self, query):
        """
        Search eBay listings.

        In mock mode, load listings from the sample JSON file.
        """
        if self.mock_mode:
            return self._search_mock_listings(query)

        raise NotImplementedError(
            "Real eBay API connection has not been implemented yet."
        )

    def _search_mock_listings(self, query):
        if not self.mock_file.exists():
            raise FileNotFoundError(
                f"Mock data file not found: {self.mock_file}"
            )

        with self.mock_file.open(encoding="utf-8") as file:
            data = json.load(file)

        listings = data.get("itemSummaries", [])

        query = query.lower()

        return [
            listing
            for listing in listings
            if query in listing.get("title", "").lower()
        ]
