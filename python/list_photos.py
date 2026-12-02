"""Get public photo URLs of a Google Maps place by fid.

Usage: python list_photos.py 0x54950a05...:0x8c5e2f8f... [--max 50]
Delivery is partial by design: read returned_count and reason.
"""

import argparse

from mapexporter import call


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("fid")
    parser.add_argument("--max", type=int, default=50, help="upper limit for this delivery (API default 200)")
    args = parser.parse_args()

    data = call("photos", {"fid": args.fid, "max_results": args.max})
    for photo in data["photos"]:
        print(photo["url"])
    # reported_total is what Google reports (may be null), not a verified album size.
    print(f"returned={data['returned_count']} reported_total={data['reported_total']} reason={data['reason']}")


if __name__ == "__main__":
    main()
