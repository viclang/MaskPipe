import sys
from pathlib import Path

# tools/presidio_codegen is a folder of scripts, not a package
sys.path.insert(0, str(Path(__file__).parents[2] / "tools" / "presidio_codegen"))
