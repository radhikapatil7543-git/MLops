import argparse
import yaml
import pandas as pd
import numpy as np
import logging
import json
import time
import os
import sys


def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def write_metrics(metrics, output_file):
    with open(output_file, "w") as f:
        json.dump(metrics, f, indent=2)


def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError("Config file not found")

    with open(config_path, "r") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid config structure")

    required_keys = ["seed", "window", "version"]
    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    if not isinstance(config["window"], int):
        raise ValueError("window must be an integer")

    np.random.seed(config["seed"])
    logging.info(f"Config loaded and validated: {config}")
    return config


def load_data(input_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError("Input file not found")

    try:
        df = pd.read_csv(input_path)
    except Exception:
        raise ValueError("Invalid CSV format")

    if df.empty:
        raise ValueError("Input CSV is empty")

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    logging.info(f"Rows loaded: {len(df)}")
    return df


def process_data(df, window):
    logging.info("Computing rolling mean")
    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    logging.info("Generating signals")
    df["signal"] = np.where(df["close"] > df["rolling_mean"], 1, 0)

    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logging(args.log_file)
    logging.info("Job started")

    start_time = time.time()

    try:
        config = load_config(args.config)
        df = load_data(args.input)
        df = process_data(df, config["window"])

        rows_processed = len(df)
        signal_rate = round(df["signal"].mean(), 4)
        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": config["version"],
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": signal_rate,
            "latency_ms": latency_ms,
            "seed": config["seed"],
            "status": "success"
        }

        logging.info(f"Metrics summary: {metrics}")
        logging.info("Job ended successfully")

        write_metrics(metrics, args.output)
        print(json.dumps(metrics, indent=2))
        sys.exit(0)

    except Exception as e:
        logging.exception("Job failed")

        metrics = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        write_metrics(metrics, args.output)
        print(json.dumps(metrics, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()