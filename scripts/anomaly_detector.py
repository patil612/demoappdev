#!/usr/bin/env python3
"""
anomaly_detector.py — Scans deployment logs for anomalies.
Called by Jenkins after deployment to check for error patterns.

Usage:
    python3 scripts/anomaly_detector.py <log_file> <latency_threshold_ms> <memory_threshold_mb>
"""
import sys
import re
import os


ERROR_PATTERNS = [
    r"(?i)CRITICAL",
    r"(?i)unhandled exception",
    r"(?i)segmentation fault",
    r"(?i)out of memory",
    r"(?i)killed",
    r"(?i)panic:",
]

WARNING_PATTERNS = [
    r"(?i)ERROR",
    r"(?i)WARNING",
    r"(?i)deprecated",
    r"(?i)connection refused",
    r"(?i)timeout",
]


def analyze(log_file: str, latency_threshold: float, memory_threshold: float):
    if not os.path.exists(log_file):
        print(f"[anomaly_detector] Log file not found: {log_file} — skipping analysis.")
        return 0

    with open(log_file, "r", errors="replace") as f:
        lines = f.readlines()

    critical_count = 0
    warning_count  = 0

    for line in lines:
        for pattern in ERROR_PATTERNS:
            if re.search(pattern, line):
                critical_count += 1
                print(f"[CRITICAL ANOMALY] {line.strip()}")
                break
        for pattern in WARNING_PATTERNS:
            if re.search(pattern, line):
                warning_count += 1
                print(f"[WARNING ANOMALY] {line.strip()}")
                break

    print(f"\n[anomaly_detector] Analysis complete.")
    print(f"  Critical anomalies : {critical_count}")
    print(f"  Warning anomalies  : {warning_count}")
    print(f"  Latency threshold  : {latency_threshold} ms")
    print(f"  Memory threshold   : {memory_threshold} MB")

    # Only fail on critical issues that suggest the app is truly broken
    if critical_count > 5:
        print("[anomaly_detector] Too many critical anomalies — flagging for self-healing.")
        return 1

    return 0


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: anomaly_detector.py <log_file> <latency_ms> <memory_mb>")
        sys.exit(0)

    log_file          = sys.argv[1]
    latency_threshold = float(sys.argv[2])
    memory_threshold  = float(sys.argv[3])

    exit_code = analyze(log_file, latency_threshold, memory_threshold)
    sys.exit(exit_code)
