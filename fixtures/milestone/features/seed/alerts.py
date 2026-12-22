import json, sys

if __name__ == "__main__":
    print(json.dumps(json.load(sys.stdin)))
