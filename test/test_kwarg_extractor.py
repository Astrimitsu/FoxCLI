import pytest

from src.foxcli import kwarg_extractor as kw


class TestIsKwarg:

    @pytest.mark.parametrize("input, expected", [
        ("-y", True),
        ("eee", False),
        ("--y", True),
        ("---eee", False),
        ("--Hello_There", True)
    ])
    def test_is_kwarg(self, input, expected):
        assert kw.is_kwarg(input) is expected

kwarg_mapping_1 = {"a": "a", "b": "b", "a_1": "c"}

class TestResolveParamName:

    @pytest.mark.parametrize("input, expected", [
        ("a", "a"),
        ("a-1", "c")
    ])
    def test_resolve_param_name(self, input, expected):
        assert kw.resolve_param_name(input, kwarg_mapping_1) == expected