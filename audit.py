#!/usr/bin/env python3
"""
Main script: one command to run the full regulatory audit.
Usage: python audit.py
Produces a complete audit report (regulatory requirements vs product sheet).
"""

from report import build_report, format_report


def main() -> None:
    report = build_report()
    print(format_report(report))


if __name__ == "__main__":
    main()
