"""Accept camelCase and snake_case query parameters.

The API documents snake_case query parameter names,
while the SvelteKit frontend sends camelCase ones
(e.g. ``includeSynonyms`` for ``include_synonyms``).
This module lets both spellings reach the same model field.

Why :func:`normalize_camel_case_query_params` rewrites the raw query string:
FastAPI declares one query parameter per model field
and drops any parameter it did not declare.
Pydantic aliases cannot declare two spellings for the same parameter,
and the model ``validation_alias`` is already used to alias nested body models.

Dependencies run before the endpoint parameters are parsed
(https://fastapi.tiangolo.com/tutorial/dependencies/),
so the normalization is registered as an app-level dependency
(see ``api.api``): it renames the camelCase query parameters
to their snake_case field name, whichever endpoint receives them.
"""

from typing import Any
from urllib.parse import parse_qsl, urlencode

from fastapi import Request
from pydantic.alias_generators import to_camel, to_snake


def normalize_camel_case_query_params(request: Request) -> None:
    """Rename every camelCase query parameter to its snake_case spelling.

    ``includeSynonyms=true`` becomes ``include_synonyms=true``.
    ``parse_qsl`` keeps repeated parameters and decodes percent-encoding,
    ``urlencode`` re-encodes them; a bare ``?flag`` becomes ``flag=``,
    which Starlette treats the same (an empty value).

    ``Request.query_params`` is cached on the request,
    so the cached value has to be dropped after the rewrite
    (see ``Request.query_params`` in Starlette).
    """
    pairs = parse_qsl(request.scope["query_string"].decode(), keep_blank_values=True)
    normalized_pairs = [(to_snake(name), value) for name, value in pairs]
    if normalized_pairs == pairs:
        return
    request.scope["query_string"] = urlencode(normalized_pairs).encode()
    request.__dict__.pop("_query_params", None)


def document_camel_case_parameters(operation: dict[str, Any]) -> None:
    """Add the camelCase spelling of the multi-word query parameters to ``operation``.

    ``operation`` is an OpenAPI operation object, modified in place.
    Multi-word snake_case parameters get a camelCase copy, marked deprecated:
    the frontend keeps sending it and existing snake_case callers keep working,
    while new callers should use the snake_case spelling.
    """
    parameters = operation.get("parameters") or []
    camel_case_parameters = []
    for parameter in parameters:
        if parameter.get("in") != "query":
            continue
        camel_case_name = to_camel(parameter["name"])
        if camel_case_name == parameter["name"]:
            continue
        alias_description = f"Alias for **{parameter['name']}**"
        camel_case_parameters.append(
            {
                **parameter,
                "description": alias_description,
                "name": camel_case_name,
                "deprecated": True,
                "schema": {
                    **parameter.get("schema", {}),
                    "title": camel_case_name,
                    "description": alias_description,
                },
            }
        )
    operation["parameters"] = [*parameters, *camel_case_parameters]
