"""Start the Memory Match graphical interface."""

import sys

from memory_match.interfaces.gui import MemoryMatchApp


def main() -> int:
    """Create the application, run it and release everything on exit."""
    app = MemoryMatchApp()
    try:
        app.run()
    finally:
        app.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
