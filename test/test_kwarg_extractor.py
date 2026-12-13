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