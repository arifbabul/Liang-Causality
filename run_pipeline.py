import argparse
from src.pipeline import run_liang_pipeline

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    results = run_liang_pipeline(args.config)
    print(results)