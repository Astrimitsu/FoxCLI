from inspect import Parameter

import pytest

import src.foxcli.coercion as c
from src.foxcli.exception_classes import CoercionError

param_str = Parameter("a_string", Parameter.POSITIONAL_OR_KEYWORD, annotation=str)


class TestCoerceArgFromParam:
    pass


class TestStrToInt:

    @pytest.mark.parametrize(
        "input, expected", [("1", 1), ("-1", -1), ("10", 10)]
    )
    def test_str_to_int(self, input, expected):
        assert c.str_to_int(input) == expected

    @pytest.mark.parametrize("input", ["eee", "", "1.5"])
    def test_invalid_int(self, input):
        with pytest.raises(CoercionError):
            c.str_to_int(input)

class TestStrToBool:

    @pytest.mark.parametrize("input, expected", [
        ("true", True),
        ("false", False),
        ("yes", True),
        ("no", False),
        ("tRUe", True),
        ("False", False)
    ])
    def test_str_to_bool(self, input, expected):
        assert c.str_to_bool(input) is expected

    @pytest.mark.parametrize("input", [
        "nyu",
        "aaaaaaa",
        "4",
        ""
    ])
    def test_invalid_str(self, input):
        with pytest.raises(CoercionError):
            c.str_to_bool(input)

class TestStrToFloat:

    @pytest.mark.parametrize("input, expected", [
        ("1.5", 1.5),
        ("3.333", 3.333),
        ("-1", -1)
    ])
    def test_str_to_float(self, input, expected):
        assert c.str_to_float(input) == pytest.approx(expected)

    @pytest.mark.parametrize("input", [
    "nyu",
    "",
    "3.3.3"
    ])
    def test_invalid_str(self, input):
        with pytest.raises(CoercionError):
            c.str_to_float(input)