"""Search Google Maps places and save them to a CSV file.

Usage: python search_places.py "coffee shop in Portland" [--pages 2] [--extra] [--ll @45.52,-122.68,13]
"""

import argparse
import csv
import json

from mapexporter import call


def cell(value):
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query")
    parser.add_argument("--pages", type=int, default=1, help="pages to collect, 1-10 (about 20 places each)")
    parser.add_argument("--hl", default="en", help="result language, e.g. en, de, ja")
    parser.add_argument("--ll", help="map viewport as @lat,lng,zoom")
    parser.add_argument("--extra", action="store_true", help="also look up emails and social profiles on each website")
    parser.add_argument("--out", default="places.csv")
    args = parser.parse_args()

    body = {"q": args.query, "page": args.pages, "hl": args.hl, "extra": args.extra}
    if args.ll:
        body["ll"] = args.ll
    data = call("search", body)

    places = data["places"]
    if data["partial"]:
        print("Partial result:", data["warnings"])
    if not places:
        print("No places found.")
        return
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(places[0].keys()))
        writer.writeheader()
        for place in places:
            writer.writerow({k: cell(v) for k, v in place.items()})
    for place in places[:5]:
        print(f"{place['name']} | {place['average_rating']} ({place['review_count']}) | {place['phone']} | fid={place['fid']}")
    print(f"Saved {len(places)} places to {args.out}")


if __name__ == "__main__":
    main()
