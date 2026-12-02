"""Download Google Maps reviews for one place by fid, following the cursor.

Usage: python list_reviews.py 0x54950a05...:0x8c5e2f8f... [--max-pages 3] [--sort 2]
Each page is one API request.
"""

import argparse
import json

from mapexporter import call


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("fid", help="place fid (0x...:0x...), from search_places or the Place ID Finder")
    parser.add_argument("--sort", type=int, default=1, choices=[1, 2, 3, 4], help="1 relevant, 2 newest, 3 highest, 4 lowest")
    parser.add_argument("--hl", default="en")
    parser.add_argument("--max-pages", type=int, default=3)
    parser.add_argument("--out", default="reviews.jsonl")
    args = parser.parse_args()

    cursor = None
    total = 0
    with open(args.out, "w", encoding="utf-8") as f:
        for _ in range(args.max_pages):
            # Keep fid, sort_by and hl identical when passing the cursor back.
            body = {"fid": args.fid, "sort_by": args.sort, "hl": args.hl}
            if cursor:
                body["cursor"] = cursor
            page = call("reviews", body)
            for review in page["reviews"]:
                f.write(json.dumps(review, ensure_ascii=False) + "\n")
            total += len(page["reviews"])
            cursor = page["next_cursor"]
            if not cursor:
                break
    print(f"Saved {total} reviews to {args.out}")


if __name__ == "__main__":
    main()
