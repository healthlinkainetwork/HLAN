"""Basic tests for the core utilities."""

from hlan.core import hello


def test_hello_default():
    assert hello() == "Hello, world!"


def test_hello_custom_name():
    assert hello("Developer") == "Hello, Developer!"
