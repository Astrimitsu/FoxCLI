from collections import deque
from collections.abc import Callable, Iterator, Mapping, Sequence
from inspect import BoundArguments, Parameter, Signature
from itertools import repeat
from math import isfinite
from types import GenericAlias, UnionType
from typing import get_args, get_origin

from . import consts
from . import error_strings as err
from .command_parser import ResolvedCommand, run_positional_preprocessors
from .exception_classes import CoercionError, InvalidCommandArgCount
from .kwarg_extractor import extract_kwargs_from_args
from .sig_utils import assert_positional_arg_count_within_bounds


def coerce_arg_from_param(arg: object, param: Parameter) -> object:
    if param.annotation is Parameter.empty:
        return arg

    annotations = get_param_types(param.annotation)

    exception_descriptions: list[str] = []
    for constructor in annotations:
        try:
            coerced_arg: object = arg

            if isinstance(arg, str):
                coerced_arg = coerce_string_to_obj(arg, constructor)

            if isinstance(coerced_arg, annotations):
                return coerced_arg

            return constructor(arg)
        except CoercionError as e:
            exception_descriptions.append(str(e))
        except ValueError:
            exception_descriptions.append(
                f"Invalid value '{arg}' for '{param.name}': expected {constructor.__name__}"
            )
        except TypeError:
            exception_descriptions.append(
                f"Unsupported type '{constructor.__name__}' for '{param.name}': requires custom coercion or a preprocessor."
            )
    raise CoercionError("\n".join(exception_descriptions))


def unwrap_generic(t: type | GenericAlias) -> type:
    if isinstance(t, GenericAlias):
        return get_origin(t)
    return t

def split_union(annotation: type | UnionType | GenericAlias) -> tuple[type | GenericAlias, ...]:
    if isinstance(annotation, UnionType):
        return tuple(get_args(annotation))
    return (annotation,)

def get_param_types(annotation: type | UnionType | GenericAlias) -> tuple[type, ...]:
    return tuple(unwrap_generic(a) for a in split_union(annotation))


def str_to_int(string: str) -> int:
    try:
        number: int = int(string)
    except ValueError:
        raise CoercionError(err.ERR_NOT_A_NUMBER.format(string))
    return number


def str_to_float(string: str) -> float:
    try:
        number: float = float(string)
        if not isfinite(number):
            raise ValueError
    except ValueError:
        raise CoercionError(err.ERR_NOT_A_NUMBER.format(string))
    return number


def str_to_bool(string: str) -> bool:
    str_lower = string.lower()
    if str_lower in consts.truthy_strings:
        return True
    elif str_lower in consts.falsy_strings:
        return False
    raise CoercionError(err.ERR_STR_NOT_TRUE_OR_FALSE.format(string))


_COERCION_REGISTRY: frozendict[type, Callable[[str], object]] = frozendict(
    {
        int: str_to_int,
        float: str_to_float,
        bool: str_to_bool,
    }
)

_UNSUPPORTED_TYPES: frozenset[type] = frozenset({list, tuple, set, frozenset})


def coerce_string_to_obj(token: str, constructor: type) -> object:
    if constructor in _UNSUPPORTED_TYPES:
        raise TypeError

    coercer = _COERCION_REGISTRY.get(constructor)
    if coercer:
        return coercer(token)
    return token


def coerce_bound_args(bound_args: BoundArguments) -> BoundArguments:
    cast_args: dict[str, object] = {}

    for arg_name, arg in bound_args.arguments.items():
        param: Parameter = bound_args.signature.parameters[arg_name]
        cast_args[arg_name] = coerce_arg_from_param(arg, param)

    return BoundArguments(bound_args.signature, cast_args)

def iter_positional_params(sig: Signature) -> Iterator[Parameter]:
    for param in sig.parameters.values():
        if param.kind > Parameter.VAR_POSITIONAL:
            break
        if param.kind is Parameter.VAR_POSITIONAL:
            yield from repeat(param)
        yield param

def run_user_coercion[K: type | GenericAlias](
    args: Sequence[object],
    sig: Signature,
    user_coercion: Mapping[K, Callable[[deque[object]], object]],
) -> list[object]:
    token_stream: deque = deque(args)
    coerced_args: list[object] = []
    try:
        for param in iter_positional_params(sig):
            if not token_stream:
                break

            coercion_fn = get_user_coercion_fn(param, user_coercion)

            if coercion_fn is not None:
                before = len(token_stream)
                coerced_args.append(coercion_fn(token_stream))
                if param.kind is Parameter.VAR_POSITIONAL and len(token_stream) >= before:
                    raise RuntimeError("Infinite loop detected while running user coercion.")
            else:
                coerced_args.append(token_stream.popleft())
    except IndexError:
        raise InvalidCommandArgCount(err.ERR_INVALID_COMMAND_ARGCOUNT)

    coerced_args.extend(token_stream)
    return coerced_args


def get_user_coercion_fn(
    param: Parameter,
    user_coercion: Mapping[type | GenericAlias, Callable[[deque[object]], object]],
) -> Callable[[deque[object]], object] | None:
    for t in split_union(param.annotation):
        if t in user_coercion:
            return user_coercion[t]

        unsubscripted = get_origin(t)
        if unsubscripted in user_coercion and unsubscripted is not None:
            return user_coercion[unsubscripted]
    return None
    


def process_command_args(
    cmd: ResolvedCommand,
    user_coercion: Mapping[type | GenericAlias, Callable[[deque[object]], object]] | None,
) -> BoundArguments:
    args, kwargs = extract_kwargs_from_args(cmd.args, cmd.fn_sig, cmd.kwarg_map)

    processed_args = run_positional_preprocessors(args, cmd)

    coerced_args = (
        run_user_coercion(processed_args, cmd.fn_sig, user_coercion)
        if user_coercion
        else processed_args
    )

    assert_positional_arg_count_within_bounds(cmd.fn_sig, coerced_args)

    cast_args = coerce_bound_args(cmd.fn_sig.bind(*coerced_args, **kwargs))

    return cast_args
