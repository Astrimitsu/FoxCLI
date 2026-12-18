import pytest

import src.foxcli.coercion as c
from src.foxcli.exception_classes import CoercionError

from inspect import Parameter

param_str = Parameter("a_string", Parameter.POSITIONAL_OR_KEYWORD, annotation=str)

class TestCoerceArgFromParam:
    pass

class TestStrToInt:

    one = "1"
    negative_one = "-1"
    ten = "10"
    nan = "eeee"

    @pytest.mark.parametrize("input, expected", [
        (one, 1),
        (negative_one, -1),
        (ten, 10)
    ])
    def test_str_to_int(self, input, expected):
        assert c.str_to_int(input) == expected

    def test_nan(self):
        with pytest.raises(CoercionError):
            c.str_to_int(self.nan)