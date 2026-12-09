"""Translation of the notes at the API boundary.

The computation code (``api.recipes``, ``api.score``) never depends on a language:
it only fills the ``id`` and ``params`` of each :class:`api.types.Note`.
This module is the single place that fills the remaining translation fields
(``icu_template`` and rendered ``message``) for the API responses,
using the server-side translations in :mod:`api.i18n`.

It is also where taxonomy ids in the note params are turned into localized labels.
The computation passes the raw id under a ``<name>Id`` param
(``originId``, ``ingredientId``, ``labelId``, ``countryId``);
here we add the localized label under ``<name>`` (``origin``, ``ingredient``,
``label``, ``country``) before rendering the message,
keeping the raw id in ``<name>Id`` for API consumers.
"""

from typing import Awaitable, Callable, Optional

import api.i18n as i18n
import api.off as off
import api.types as types
from api.lang import two_letter_lang_code

# Resolver for a ``<name>Id`` note param: given a language and a raw id,
# return the localized label (or ``None`` when the id is unknown).
LabelResolver = Callable[[str, str], Awaitable[Optional[str]]]

# Map a ``<name>Id`` param name to the taxonomy the id belongs to.
# Only params ending in ``Id`` are considered; the matching label param is
# named after the param without the ``Id`` suffix (``originId`` -> ``origin``).
# Note params are camelCase like every other API field; the raw ids are kept
# unchanged (they are data, e.g. ``en:france``).
ID_PARAM_SUFFIX = "Id"
ID_PARAM_RESOLVERS: dict[str, LabelResolver] = {
    "originId": off.localized_origin_label,
    "ingredientId": off.localized_ingredient_label,
    "labelId": off.localized_label_label,
    "countryId": off.localized_country_label,
}


async def localize_note_params(note: types.Note, lang: str) -> None:
    """Add the localized label of each ``<name>Id`` param under ``<name>``.

    The raw id is kept under ``<name>Id``. When the id cannot be resolved in the
    taxonomy, the label falls back to the raw id, so the note always renders.
    Unknown ``Id`` params (no known taxonomy) are left untouched.
    """
    two_letter_lang = two_letter_lang_code(lang)
    for param_name, resolver in ID_PARAM_RESOLVERS.items():
        raw_id = note.params.get(param_name)
        if raw_id is None:
            continue
        label_param_name = param_name[: -len(ID_PARAM_SUFFIX)]
        label = await resolver(two_letter_lang, str(raw_id))
        note.params[label_param_name] = label if label is not None else raw_id


async def translate_notes(
    notes: list[types.Note] | None, lang: str | None
) -> list[types.Note] | None:
    """Fill the translation fields of the notes for the API response.

    The computation only sets ``id`` and ``params``;
    this is where taxonomy ids become localized labels
    (see :func:`localize_note_params`) and where the notes get their
    ``icu_template`` and rendered ``message``.
    The notes are translated in place and returned as is,
    ``None`` is passed through.
    """
    if notes is None:
        return None
    lang = lang or "en"
    for note in notes:
        await localize_note_params(note, lang)
        note.icu_template, note.message = i18n.translate(note.id, note.params, lang)
    return notes


async def translate_ingredients_notes(
    ingredients_notes: dict[str, list[types.Note]] | None, lang: str | None
) -> dict[str, list[types.Note]] | None:
    """Same as :func:`translate_notes`, for the per-ingredient notes mapping."""
    if ingredients_notes is None:
        return None
    return {
        ingredient_id: await translate_notes(notes, lang) or []
        for ingredient_id, notes in ingredients_notes.items()
    }


async def translate_ingredients(
    ingredients: list[types.RecipeIngredient], lang: str | None
) -> None:
    """Translate the notes of parsed ingredients in place (``parse_text`` response)."""
    for ingredient in ingredients:
        await translate_notes(ingredient.notes, lang)


async def translate_green_score(
    response: types.GreenScoreResponse, lang: str | None
) -> types.GreenScoreResponse:
    """Translate the recipe-level and per-ingredient notes of a green-score response.

    Both note collections are translated in place and the same response is returned,
    so the endpoint stays a simple call:
    ``return await translate_green_score(types.GreenScoreResponse(...), request.lang)``.
    """
    await translate_notes(response.notes, lang)
    await translate_ingredients_notes(response.ingredients_notes, lang)
    return response
