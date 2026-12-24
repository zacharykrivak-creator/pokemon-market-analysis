import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
from pathlib import Path
from types import SimpleNamespace

from app.services.matcher import match_listing


# Temporary target card for testing
card = SimpleNamespace(
    name="Charizard",
    number="4",
    card_set=SimpleNamespace(
        name="Base Set",
        total_cards=102
    )
)

# Load the mock eBay response
mock_file = Path("../data/sample_data/ebay_browse_mock.json")

with mock_file.open(encoding="utf-8") as file:
    data = json.load(file)

# Test every listing
for listing in data["itemSummaries"]:
    result = match_listing(
        title=listing["title"],
        card=card,
        condition_raw=listing.get("condition")
    )

    print("-" * 70)
    print(listing["title"])
    print(f"Status: {result['match_status']}")
    print(f"Condition: {result['condition']}")
    print(f"Grading: {result['grading_company']} {result['grade']}")
    print(f"Reason: {result['reason']}")
