from inspect import Parameter

import pytest

from src.foxcli import kwarg_extractor as kw
from src.foxcli.consts import ANY_KWARGS
from src.foxcli.exception_classes import InvalidCommandArgCount, KwargNotFound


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

    @pytest.mark.parametrize(
        "input_token, expected",
        [("a", "a"), ("--a-1", "c"), ("--not-in-map", "not_in_map")],
    )
    def test_resolve_param_name(self, input_token, expected):
        assert kw.resolve_param_name(input_token, kwarg_map) == expected


fn_kwargs: dict[str | sentinel, object] = {"a": "string", "b": False}
fn_any_kwargs = {"a": Parameter.empty, "b": True, ANY_KWARGS: 3}


class TestValidateParamExists:

    @pytest.mark.parametrize(
        "input_token, kwargs",
        [
            ("a", fn_kwargs),
            ("b", fn_kwargs),
            ("a", fn_any_kwargs),
            ("k", fn_any_kwargs),
        ],
    )
    def test_validate_param_exists(self, input_token, kwargs):
        kw.validate_param_exists(input_token, kwargs)

    def test_validate_param_not_exists(self):
        with pytest.raises(KwargNotFound):
            kw.validate_param_exists("k", fn_kwargs)


class TestGetKwargParamDefault:

    @pytest.mark.parametrize(
        "input_token, kwargs, expected",
        [
            ("a", fn_kwargs, "string"),
            ("b", fn_kwargs, False),
            ("a", fn_any_kwargs, Parameter.empty),
            ("k", fn_any_kwargs, 3),
        ],
    )
    def test_get_kwarg_param_default(self, input_token, kwargs, expected):
        assert kw.get_kwarg_param_default(input_token, kwargs) == expected

    def test_kwarg_param_not_exist(self):
        with pytest.raises(ValueError):
            kw.get_kwarg_param_default("k", fn_kwargs)

class TestConsumeKwargValue:

    def test_successful_consume(self):
        kw.consume_kwarg_value(iter(["a_value"]), "a_kwarg")

    @pytest.mark.parametrize("iterator, exception", [
        (iter(["--kwarg"]), ValueError),
        (iter([]), StopIteration)
    ])
    def test_unsuccessful_consume(self, iterator, exception):
        with pytest.raises(InvalidCommandArgCount) as exc_info:
            kw.consume_kwarg_value(iterator, "oh no")
        assert isinstance(exc_info.value.__cause__, exception)