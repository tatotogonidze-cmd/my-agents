"""Convenience visual & burst-frame capture CLI: python -m my_agents.capture ..."""
import sys
from .sensors import main

if __name__ == "__main__":
    main(["vision", *sys.argv[1:]])
