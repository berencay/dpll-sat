"""Allow `python -m dpll file.cnf`."""

import sys

from dpll.cli import main

sys.exit(main())
