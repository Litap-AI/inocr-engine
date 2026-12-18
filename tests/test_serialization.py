from ocr_engine import _plain


def test_plain_converts_nested_values():
    value = {"a": [1, 2, {"b": "text"}], "c": None}
    assert _plain(value) == value


def test_plain_converts_tuple():
    assert _plain((1, "x")) == [1, "x"]
