import pytest

from src.foxcli import kwarg_extractor as kw
from src.foxcli.consts import ANY_KWARGS
from src.foxcli.exception_classes import KwargNotFound


class TestIsKwarg:

    @pytest.mark.parametrize(
        "input, expected",
        [
            ("-y", True),
            ("eee", False),
            ("--y", True),
            ("---eee", False),
            ("--Hello_There", True),
        ],
    )
    def test_is_kwarg(self, input, expected):
        assert kw.is_kwarg(input) is expected


kwarg_map = {"a": "a", "b": "b", "a_1": "c"}


class TestResolveParamName:

    @pytest.mark.parametrize("input, expected", [("a", "a"), ("a-1", "c")])
    def test_resolve_param_name(self, input, expected):
        assert kw.resolve_param_name(input, kwarg_map) == expected

fn_kwargs: dict[str | sentinel, object] = {"a" : str, "b": bool}
fn_any_kwargs = {"a" : str, "b": bool, ANY_KWARGS: int}

class TestValidateParamExists:

    @pytest.mark.parametrize("input, kwargs", [
        ("a", fn_kwargs),
        ("b", fn_kwargs),
        ("a", fn_any_kwargs),
        ("k", fn_any_kwargs)
    ])
    def test_validate_param_exists(self, input, kwargs):
        kw.validate_param_exists(input, kwargs)


    def test_validate_param_not_exists(self):
        with pytest.raises(KwargNotFound):
            kw.validate_param_exists("k", fn_kwargs)