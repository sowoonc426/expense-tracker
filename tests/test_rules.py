from expense_tracker.services.rules import infer_pattern

def test_infer_pattern_basic():
    assert infer_pattern("SPOTIFY AB123") == "SPOTIFY"

def test_infer_pattern_strips_symbols():
    assert infer_pattern("UBER *TRIP 4567") == "UBER"

def test_infer_pattern_empty():
    assert infer_pattern("") == ""