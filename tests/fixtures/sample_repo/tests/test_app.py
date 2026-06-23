from sample_repo.src.app import greet


def test_greet() -> None:
    assert greet("world") == "Hello, world!"
