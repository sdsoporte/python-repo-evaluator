import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from app import greet


def test_greet() -> None:
    assert greet("world") == "Hello, world!"
