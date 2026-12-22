import json
import sys

from invoice import quote


def main():
    try:
        print(json.dumps(quote(json.load(sys.stdin))))
    except ValueError:
        print("invalid order", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
