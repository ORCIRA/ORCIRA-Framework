"""Entry point for the restricted local workshop."""
from trial import serve
from pathlib import Path
import sys
if __name__=='__main__':serve(Path(sys.argv[1]))
