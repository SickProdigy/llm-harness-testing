import argparse

from settings import load_settings
from worker import select_jobs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config")
    parser.add_argument("jobs", nargs="*")
    args = parser.parse_args()
    load_settings(args.config)
    for job in select_jobs(args.jobs):
        print(job)


if __name__ == "__main__":
    main()
