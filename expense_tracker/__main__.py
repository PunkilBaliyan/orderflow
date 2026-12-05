"""Lets you run the package with: python -m expense_tracker"""

import sys

from expense_tracker.cli import main, setup_logging

if __name__ == "__main__":
    setup_logging()
    sys.exit(main())
