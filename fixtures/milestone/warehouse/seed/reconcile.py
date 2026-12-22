import json
import sys
from ledger import replay


def main():
    try:
        print(json.dumps(replay(json.load(sys.stdin)), sort_keys=True))
    except ValueError:
        print("invalid batch", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
