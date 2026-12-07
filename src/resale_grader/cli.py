import argparse

from resale_grader.data import loadListings
from resale_grader.pricing import priceStats
from resale_grader.search import AttributeIndex


def main():
    parser = argparse.ArgumentParser(description="Search and analyze resale listings")

    # structure
    # Parser - main cli
    # subparser  command   Search first one added
    # subparsers is available commands, searchparser manages all of the search related args

    subparsers = parser.add_subparsers(dest="command", required=True)
    searchParser = subparsers.add_parser("search", help="Search resale listings")

    # define arguments. what imputs are allowed

    searchParser.add_argument(
        "--brand", type=str, default=None, help="Filter listings by brand"
    )
    searchParser.add_argument(
        "--category", type=str, default=None, help="Filter listings by category"
    )
    searchParser.add_argument(
        "--condition",
        type=int,
        choices=[1, 2, 3, 4, 5],
        default=None,
        help="Filter listings by condition",
    )
    searchParser.add_argument(
        "--min-price", type=float, default=None, help="Filter listings by min-price"
    )
    searchParser.add_argument(
        "--max-price", type=float, default=None, help="Filter listings by max-price"
    )
    searchParser.add_argument(
        "--limit", type=int, default=20, help="Choose how max listings returned"
    )
    searchParser.add_argument(
        "--data", type=str, default="data/subset_100k.tsv", help="Choose data source"
    )

    args = parser.parse_args()

    # add Filters
    filters = [
        args.brand,
        args.category,
        args.condition,
        args.min_price,
        args.max_price,
    ]

    if args.min_price is not None and args.max_price is not None:
        if args.min_price > args.max_price:
            parser.error("Minimum price cannot exceed maximum price")

    if args.min_price is not None and args.min_price < 0:
        parser.error("Prices must be positive")

    if args.max_price is not None and args.max_price < 0:
        parser.error("Prices must be positive")

    if args.limit < 1:
        parser.error("Limit must be at least 1")

    if all(f is None for f in filters):
        parser.error("At least one search filter required")

    # load the listings
    listings = loadListings(args.data)

    index = AttributeIndex()
    index.build(listings)

    results = index.search(
        args.brand, args.category, args.condition, args.min_price, args.max_price
    )

    # sort listings from cheapest to most expensive
    results.sort(key=lambda listingID: listings.iloc[listingID]["price"])

    # results needs to be shortened to the limit
    limitResults = results[: args.limit]

    prices = []

    for r in results:
        prices.append(listings.iloc[r]["price"])

    stats = priceStats(prices)

    print("\nSearch Statistics")
    print("-------------------------")

    for key, value in stats.items():
        if value is None:
            print(f"{key}: N/A")
        elif key == "Count":
            print(f"{key}: {value}")
        else:
            print(f"{key}: ${value:.2f}")

    print("\nListings")
    print("-------------------------")

    for listingID in limitResults:
        row = listings.iloc[listingID]

        print(f"Name: {row['name']}")
        print(f"Brand: {row['brand_name']}")
        print(f"Category: {row['category_name']}")
        print(f"Condition: {row['item_condition_id']}")
        print(f"Price: ${row['price']:.2f}")
        print("-------------------------")


if __name__ == "__main__":
    main()
