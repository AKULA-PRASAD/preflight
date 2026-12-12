import os
import sys

# Allow `import preflight` from ./src without an install, for the test suite and examples.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
