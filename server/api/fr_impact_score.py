"""French environmental impact score business logic.

The score is computed by Open Food Facts (through ecobalyse). OFF expects an
"ingredient text" (a free-text list of ingredients), so this module builds that
text from the recipe ingredients, calls OFF, then maps its response into our
own typed response.

The ingredient text is always built in english, except for french where we use
french, because OFF parses and labels best in those languages. Every label is
re-resolved from the OFF taxonomies in the target language, so it does not
depend on the language the frontend sent.
"""

import logging

import api.exceptions as exceptions
import api.off as off
import api.types as types
from api.lang import two_letter_lang_code

logger = logging.getLogger(__name__)

# The only country supported by the FR impact score for now. Kept as a constant
# because it is a business rule (expected to grow in the future).
SUPPORTED_COUNTRY = "FR"

# The "cc" we tell OFF the impact is computed for is France, but the ingredient
# text language depends on the request language: french for "fr", english for
# everything else. This maps a target language to the origin wording.
ORIGIN_LABEL = {
    "fr": "origine",
    "en": "origin",
}


def text_language(lang: str | None) -> str:
    """The language used to build the ingredient text and tell OFF about it.

    French for a french request, english for every other language (including
    no language). Values other than these two are normalized to their
    2-letter form first.
    """
    if lang is None:
        return "en"
    return "fr" if two_letter_lang_code(lang) == "fr" else "en"


async def localized_ingredient_name(lang: str, ingredient: types.RecipeIngredientInput) -> str:
    """Name of an ingredient: taxonomy name by id, else the free-text name."""
    codified = ingredient.codified_ingredient
    if codified is not None:
        name = await off.localized_ingredient_label(lang, codified.id)
        if name is not None:
            return name
    return ingredient.name


async def localized_origin_name(lang: str, origin: types.TaxonomyItem) -> str:
    """Origin name: taxonomy name by id, else the item's own label."""
    if origin.id is not None:
        name = await off.localized_origin_label(lang, origin.id)
        if name is not None:
            return name
    return origin.label


async def localized_label_name(lang: str, label: types.TaxonomyItem) -> str:
    """Label name: taxonomy name by id, else the item's own label."""
    if label.id is not None:
        name = await off.localized_label_label(lang, label.id)
        if name is not None:
            return name
    return label.label


async def build_ingredient_line(ingredient: types.RecipeIngredientInput, lang: str) -> str:
    """One line of the OFF ingredient text, without the trailing newline.

    Format: ``<name> (origin: <origin>) <weight> g <labels...>``
    (``origine`` instead of ``origin`` in french). The origin and labels parts
    are omitted when absent, and labels are space-separated.
    """
    parts = [await localized_ingredient_name(lang, ingredient)]
    if ingredient.origin is not None:
        origin = await localized_origin_name(lang, ingredient.origin)
        parts.append(f"({ORIGIN_LABEL[lang]}: {origin})")
    parts.append(f"{ingredient.weight} g")
    # ALEX: disabled for now because OFF does not parse labels well
    # for label in ingredient.labels:
    #    parts.append(await localized_label_name(lang, label))
    return " ".join(parts)


async def build_ingredients_text(ingredients: list[types.RecipeIngredientInput], lang: str) -> str:
    """The full OFF ingredient text: one line per ingredient, ``\\n``-separated."""
    lines = [await build_ingredient_line(ingredient, lang) for ingredient in ingredients]
    return "\n".join(lines)


def build_quantity(ingredients: list[types.RecipeIngredientInput]) -> str:
    """The total product quantity sent to OFF, as ``"<grams> g"``.

    OFF's ecobalyse computation needs a product quantity to turn the per-100
    values into a per-product score; without it the computation is skipped
    (``unknown_product_quantity``). It is the sum of the ingredient weights,
    which are all expressed in grams.
    """
    total_grams = sum(ingredient.weight for ingredient in ingredients)
    # ``g`` format drops trailing zeros (e.g. "630 g" rather than "630.0 g").
    return f"{total_grams:g} g"


def ecobalyse_match(
    ingredient: types.OFFEnvironmentalImpactIngredient,
) -> types.FrImpactEcobalyse | None:
    """The ecobalyse match of an OFF ingredient, or ``None`` when not scored.

    A direct ``ecobalyse_id`` wins over a proxy; a proxy uses its
    ``ecobalyse_proxy_name``. When neither is present, the ingredient could not
    be scored.
    """
    if ingredient.ecobalyse_id:
        return types.FrImpactEcobalyse(
            id=ingredient.ecobalyse_id,
            name=ingredient.ecobalyse_name or "",
            is_proxy=False,
        )
    if ingredient.ecobalyse_proxy_id:
        return types.FrImpactEcobalyse(
            id=ingredient.ecobalyse_proxy_id,
            name=ingredient.ecobalyse_proxy_name or "",
            is_proxy=True,
        )
    return None


def _to_stages(stages: types.OFFEnvironmentalImpactStages | None) -> types.FrImpactStages:
    """Map OFF stages to our response model (all optional)."""
    if stages is None:
        return types.FrImpactStages()
    return types.FrImpactStages(
        assembly=stages.assembly,
        distribution=stages.distribution,
        end_of_life=stages.end_of_life,
        materials=stages.materials,
        packaging=stages.packaging,
        transform=stages.transform,
        transports=stages.transports,
        usage=stages.usage,
    )


def _to_composition(
    composition: list[types.OFFEnvironmentalImpactComposition],
) -> list[types.FrImpactCompositionItem]:
    """Map OFF composition entries, skipping the ones without a usable score."""
    items: list[types.FrImpactCompositionItem] = []
    for entry in composition:
        if entry.score is None or entry.score.ecs is None:
            continue
        items.append(
            types.FrImpactCompositionItem(
                name=entry.name or "",
                mass=entry.mass or 0.0,
                score=types.FrImpactCompositionScore(ecs=entry.score.ecs),
            )
        )
    return items


def build_response(
    recipe: types.RecipeInput,
    off_ingredients: list[types.OFFEnvironmentalImpactIngredient],
    impact: types.OFFEnvironmentalImpact,
) -> types.FrImpactScoreResponse:
    """Map a computed OFF environmental impact to our typed response.

    ``off_ingredients`` must be aligned with ``recipe`` (same length and order),
    which :func:`compute_fr_impact_score` guarantees before calling this.
    The response ingredients reuse the request line ids, so per-ingredient
    results can be correlated back to the input rows like the green-score.
    """
    ecobalyse_response = impact.ecobalyse_response
    # compute_fr_impact_score guarantees a computed response with scores.
    assert ecobalyse_response is not None and ecobalyse_response.score is not None
    assert ecobalyse_response.score.ecs is not None
    assert impact.ecs_per is not None
    assert impact.ecs_per_100g_or_100ml is not None

    ingredients: list[types.FrImpactIngredient] = []
    missing_ingredient_ids: list[str] = []
    for line, off_ingredient in zip(recipe, off_ingredients):
        match = ecobalyse_match(off_ingredient)
        if match is None:
            missing_ingredient_ids.append(line.id)
        ingredients.append(
            types.FrImpactIngredient(
                id=line.id,
                name=off_ingredient.text or "",
                taxonomy_id=(off_ingredient.id if off_ingredient.is_in_taxonomy else None),
                ecobalyse=match,
            )
        )

    return types.FrImpactScoreResponse(
        ecs_per_product=impact.ecs_per_product
        if impact.ecs_per_product is not None
        else ecobalyse_response.score.ecs,
        ecs_per_100g_or_100ml=impact.ecs_per_100g_or_100ml,
        ecs_per=impact.ecs_per,
        stages=_to_stages(ecobalyse_response.stages),
        composition=_to_composition(ecobalyse_response.composition),
        ingredients=ingredients,
        missing_ingredient_ids=missing_ingredient_ids,
    )


async def compute_fr_impact_score(
    request: types.FrImpactScoreRequest,
) -> types.FrImpactScoreResponse:
    """Compute the french environmental impact score of a recipe.

    Steps:
    1. check the country is supported (France only for now),
    2. build the OFF ingredient text in the target language,
    3. call OFF, which returns the score and the ingredients it parsed,
    4. ensure OFF parsed as many ingredients as the request had (else the score
       would be about a different recipe),
    5. map OFF's response to our own response.

    When ``request.debug`` is set, the response ``debug`` field is filled with
    the ingredient text sent to OFF and OFF's whole raw response.

    :raises exceptions.FrImpactUnsupportedCountryError: unsupported country
    :raises exceptions.FrImpactSkippedError: OFF skipped the computation
    :raises exceptions.FrImpactParseError: OFF parsed a different number of ingredients
    :raises exceptions.FrImpactOFFError: the OFF call failed
    """
    if request.country != SUPPORTED_COUNTRY:
        raise exceptions.FrImpactUnsupportedCountryError(request.country)

    lang = text_language(request.lang)
    text = await build_ingredients_text(request.ingredients, lang)
    quantity = build_quantity(request.ingredients)
    if request.debug:
        off_response, off_raw = await off.get_environmental_impact_raw(
            text, lang, request.country, quantity
        )
    else:
        off_response, off_raw = (
            await off.get_environmental_impact(text, lang, request.country, quantity),
            None,
        )

    impact = off_response.product.environmental_impact
    if impact is None:
        raise exceptions.FrImpactOFFError("environmental impact is missing from the OFF response")
    if impact.ecobalyse_skipped:
        raise exceptions.FrImpactSkippedError(impact.ecobalyse_skip_reason)
    if impact.ecobalyse_response is None or impact.ecobalyse_response.score is None:
        raise exceptions.FrImpactOFFError("ecobalyse response is missing from the OFF response")

    off_ingredients = off_response.product.ingredients
    if len(off_ingredients) != len(request.ingredients):
        raise exceptions.FrImpactParseError(len(request.ingredients), len(off_ingredients))

    response = build_response(request.ingredients, off_ingredients, impact)
    if off_raw is not None:
        response.debug = types.FrImpactScoreDebug(off_text=text, off_response=off_raw)
    return response
