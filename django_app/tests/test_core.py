import pytest
import sys
import os

# Add the parent directory to sys.path so we can import core
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.generator import generate
from core.verifier import verify


def test_generate_easy():
    """Test that easy level generates a valid, unique puzzle."""
    puzzle = generate(level="easy", seed=42)
    assert puzzle["grid_size"] == 9
    assert len(puzzle["cages"]) > 0
    assert "solution" in puzzle
    assert verify(puzzle) is True


def test_generate_medium():
    """Test that medium level generates a valid, unique puzzle."""
    puzzle = generate(level="medium", seed=99)
    assert puzzle["grid_size"] == 9
    assert len(puzzle["cages"]) > 0
    assert verify(puzzle) is True


def test_generate_hard():
    """Test that hard level generates a valid, unique puzzle."""
    puzzle = generate(level="hard", seed=123)
    assert puzzle["grid_size"] == 9
    assert len(puzzle["cages"]) > 0
    assert verify(puzzle) is True


def test_verify_unique_solution():
    """Test that verify() correctly identifies unique solutions."""
    puzzle = generate("medium", 42)
    assert verify(puzzle) is True


def test_seed_reproducibility():
    """Test that the same seed produces the same puzzle."""
    puzzle1 = generate("medium", 42)
    puzzle2 = generate("medium", 42)
    assert puzzle1["cages"] == puzzle2["cages"]
    assert puzzle1["solution"] == puzzle2["solution"]