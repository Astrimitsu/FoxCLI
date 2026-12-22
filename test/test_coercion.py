from inspect import Parameter
from pathlib import Path

import pytest

import src.foxcli.coercion as c
from src.foxcli.exception_classes import CoercionError

param_str = Parameter("a_string", Parameter.POSITIONAL_OR_KEYWORD, annotation=str)
param_int = Parameter("an_int", Parameter.KEYWORD_ONLY, annotation=int)
param_path = Parameter("a_path", Parameter.POSITIONAL_ONLY, annotation=Path)
param_int_or_str = Parameter("path", Parameter.VAR_POSITIONAL, annotation=int | str)
param_empty = Parameter("no_annotation", Parameter.POSITIONAL_OR_KEYWORD)


class TestCoerceArgFromParam:

    @pytest.mark.parametrize("input_string, param, expected", [
        ("foxes", param_str, "foxes"),
        ("33", param_int, 33),
        ("C:/fox_folder", param_path, Path("C:/fox_folder")),
        ("10", param_int_or_str, 10),
        ("foxes", param_int_or_str, "foxes"),
        ("empty", param_empty, "empty")
    ])
    def test_coerce_arg_from_param(self, input_string, param, expected):
     assert c.coerce_arg_from_param(input_string, param) == expected


class TestStrToInt:

    @pytest.mark.parametrize("input, expected", [("1", 1), ("-1", -1), ("10", 10)])
    def test_str_to_int(self, input, expected):
        assert c.str_to_int(input) == expected

    @pytest.mark.parametrize("input", ["eee", "", "1.5"])
    def test_invalid_int(self, input):
        with pytest.raises(CoercionError):
            c.str_to_int(input)


class TestStrToBool:

    @pytest.mark.parametrize(
        "input, expected",
        [
            ("true", True),
            ("false", False),
            ("yes", True),
            ("no", False),
            ("tRUe", True),
            ("False", False),
        ],
    )
    def test_str_to_bool(self, input, expected):
        assert c.str_to_bool(input) is expected

    @pytest.mark.parametrize("input", ["nyu", "aaaaaaa", "4", ""])
    def test_invalid_str(self, input):
        with pytest.raises(CoercionError):
            c.str_to_bool(input)


class TestStrToFloat:

    @pytest.mark.parametrize(
        "input, expected", [("1.5", 1.5), ("3.333", 3.333), ("-1", -1)]
    )
    def test_str_to_float(self, input, expected):
        assert c.str_to_float(input) == pytest.approx(expected)

    @pytest.mark.parametrize("input", ["nyu", "", "3.3.3"])
    def test_invalid_str(self, input):
        with pytest.raises(CoercionError):
            c.str_to_float(input)

class TestCoerceStringToObj:

    @pytest.mark.parametrize("string, constructor, expected", [
        ("true", bool, True),
        ("49", int, 49),
        ("1.5", float, 1.5),
        ("dunno", Path, "dunno")
    ])
    def test_coerce_string_to_obj(self, string, constructor, expected):
        assert c.coerce_string_to_obj(string, constructor) == expected