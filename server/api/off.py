"""Calls to openfoodfacts API"""

from typing import Iterable, Optional
import asyncio

from async_lru import alru_cache as async_cache
import openfoodfacts
import openfoodfacts.api as off_api_module
import openfoodfacts.taxonomy as taxonomy

import api.exceptions as exceptions
from api.types import OFFIngredient, OFFEnvironmentalImpactResponse
from api.settings import OpenFoodFactsEnvironments, get_settings

USER_AGENT = "Score-my-recipe - openfoodfacts"


def off_env_setting(off_env: OpenFoodFactsEnvironments) -> openfoodfacts.Environment:
    """Get the corresponding openfoodfacts.Environment for the given OpenFoodFactsEnvironments enum value."""
    if off_env == OpenFoodFactsEnvironments.STAGING:
        return openfoodfacts.Environment.net
    else:
        return openfoodfacts.Environment.org


off_api = openfoodfacts.API(
    user_agent=USER_AGENT,
    version="v3",
    environment=off_env_setting(get_settings().openfoodfacts_env),
)


async def parse_text(text: str, lang: str) -> list[OFFIngredient]:
    """Parse a text and return a list of ingredients"""
    # TODO: handle RuntimeError case
    # useful example if you want to test the parsing API with curl:
    # ```bash
    # curl -X PATCH "https://world.openfoodfacts.net/api/v3/product/test" \
    #     -H "User-Agent: test parsing" \
    #     --cookie "session=" \
    #     -H "Content-Type: application/json" \
    #     -d '{
    #         "lc": "fr",
    #         "cc": "fr",
    #         "fields": "ingredients",
    #         "product": {
    #         "ingredients_text_fr": "2 œuf, 2kg de patates bio et vegan de france, 300ml de lait, 20g de tomate concentrée, persil"
    #         }
    #     }'
    # ```
    # TODO: change openfoodfacts package to be able to use async ?
    ingredients_data = await asyncio.to_thread(off_api.product.parse_ingredients, text, lang)
    return [OFFIngredient(**ingredient) for ingredient in ingredients_data]


async def get_environmental_impact(
    text: str, lang: str, country: str, quantity: str
) -> OFFEnvironmentalImpactResponse:
    """Ask OFF to compute the french environmental impact score of ``text``.

    We cannot reuse ``product.parse_ingredients`` because it hardcodes the
    ``fields`` (``ingredients`` only) and does not send ``cc``. This function
    mirrors it, but also requests ``environmental_impact`` and ``misc_tags``
    and sends the country.

    The request is the OFF v3 ``PATCH /product/test`` endpoint: using the
    ``test`` code means nothing is persisted on the OFF side.

    :param text: the ingredient text, already built in the ``lang`` language
    :param lang: 2-letter language code of ``text`` (``lc``), also set as ``tags_lc``
    :param country: 2-letter country code (``cc``), lowercased
    :param quantity: total product quantity (e.g. ``"630 g"``). OFF's ecobalyse
        computation needs it to turn the per-100 values into a per-product
        score; without it the computation is skipped.
    :raises exceptions.FrImpactOFFError: when the HTTP call fails or OFF returns errors
    """
    result, _raw = await get_environmental_impact_raw(text, lang, country, quantity)
    return result


async def get_environmental_impact_raw(
    text: str, lang: str, country: str, quantity: str
) -> tuple[OFFEnvironmentalImpactResponse, dict]:
    """Like :func:`get_environmental_impact`, also returning OFF's raw JSON.

    The second item is the response body exactly as decoded from OFF,
    so callers can expose it for debugging.
    """
    env = get_settings().openfoodfacts_env
    # The public API v3 "test" product endpoint, on the same server as off_api.
    url = f"{off_api.product.base_url}/api/v3/product/test"
    lang = lang.lower()
    body = {
        "lc": lang,
        "tags_lc": lang,
        # cc is the country the impact is computed for (only France is
        # supported by the FR impact score, but we don't hardcode it here).
        "cc": country.lower(),
        "fields": "ingredients,environmental_impact,misc_tags",
        "product": {
            f"ingredients_text_{lang}": text,
            "quantity": quantity,
        },
    }

    def _call():
        """Send the blocking request, reusing the SDK's session and auth."""
        return off_api_module.http_session.patch(
            url,
            auth=off_api_module.get_http_auth(off_env_setting(env)),
            json=body,
            timeout=30,
        )

    try:
        response = await asyncio.to_thread(_call)
    except Exception as e:  # noqa: BLE001 - network errors are varied
        raise exceptions.FrImpactOFFError(f"environmental impact request failed: {e}") from e

    if not response.ok:
        raise exceptions.FrImpactOFFError(
            f"environmental impact request failed: {response.status_code} {response.text}"
        )
    data = response.json()
    result = OFFEnvironmentalImpactResponse(**data)
    if result.errors:
        raise exceptions.FrImpactOFFError(
            "environmental impact request returned errors: "
            + "; ".join(str(error) for error in result.errors)
        )
    return result, data


# type helper, we first have the id, then the label, then the synonyms,
# then any additional properties
TaxonomyLangLabelType = list[tuple[str, str, list[str], list[Optional[str]]]]


def taxonomy_lang_label_and_synonyms(
    lang: str,
    entries: Iterable[taxonomy.TaxonomyNode],
    *properties: str,
) -> TaxonomyLangLabelType:
    """Get the list of (id, label, synonyms) for a given language from a list of
    taxonomy entries.

    Both label and synonyms fall back to the "xx" (neutral) language then to
    english if they are not available in the requested language.
    """
    result: TaxonomyLangLabelType = []
    for entry in entries:
        label = entry.names.get(lang, entry.names.get("xx", entry.names.get("en", entry.id)))
        synonyms = entry.synonyms.get(lang, entry.synonyms.get("xx", entry.synonyms.get("en", [])))
        property_values = [_property_value(entry, prop) for prop in properties]
        data = (entry.id, label, synonyms, property_values)
        result.append(data)
    return result


def _node_label(node: "taxonomy.TaxonomyNode", lang: str) -> str:
    """Localized label of a taxonomy node, with the same language fallback as
    :func:`taxonomy_lang_label_and_synonyms` (``lang`` -> ``xx`` -> ``en`` -> id)."""
    return node.names.get(lang, node.names.get("xx", node.names.get("en", node.id)))


@async_cache(maxsize=200)
async def localized_origin_label(lang: str, origin_id: str) -> Optional[str]:
    """Localized label of an origin id (e.g. ``"en:france"``), ``None`` if unknown."""
    origins_taxonomy = await get_origins_taxonomy()
    node = origins_taxonomy[origin_id]
    return _node_label(node, lang) if node is not None else None


@async_cache(maxsize=200)
async def localized_ingredient_label(lang: str, ingredient_id: str) -> Optional[str]:
    """Localized label of an ingredient id (e.g. ``"en:apple"``), ``None`` if unknown."""
    ingredients_taxonomy = await get_ingredients_taxonomy()
    node = ingredients_taxonomy[ingredient_id]
    return _node_label(node, lang) if node is not None else None


@async_cache(maxsize=200)
async def localized_label_label(lang: str, label_id: str) -> Optional[str]:
    """Localized label of a label id (e.g. ``"en:eu-organic"``), ``None`` if unknown."""
    labels_taxonomy = await get_labels_taxonomy()
    node = labels_taxonomy[label_id]
    return _node_label(node, lang) if node is not None else None


@async_cache(maxsize=200)
async def localized_country_label(lang: str, country_code: str) -> Optional[str]:
    """Localized name of a country given its ISO-2 code (e.g. ``"FR"``).

    The distance note stores the country as an ISO-2 code (like the green-score
    request), not an origin taxonomy id. We map it to the matching country origin
    (``origins_by_country_code``) and reuse the origin label for consistency.
    Returns ``None`` when the code is unknown.
    """
    origin_id = (
        (await origins_by_country_code()).get(country_code.upper()) if country_code else None
    )
    if origin_id is None:
        return None
    return await localized_origin_label(lang, origin_id)


@async_cache(maxsize=1)
async def get_origins_taxonomy() -> taxonomy.Taxonomy:
    """Get the origins taxonomy from Open Food Facts API"""
    origins_taxonomy = await asyncio.to_thread(
        taxonomy.get_taxonomy,
        taxonomy.TaxonomyType.origin,
        cache_dir=get_settings().cache_dir,
    )
    return origins_taxonomy


@async_cache(maxsize=1)
async def get_ingredients_taxonomy() -> taxonomy.Taxonomy:
    """Get the ingredients taxonomy from Open Food Facts API"""
    ingredients_taxonomy = await asyncio.to_thread(
        taxonomy.get_taxonomy,
        taxonomy.TaxonomyType.ingredient,
        cache_dir=get_settings().cache_dir,
    )
    return ingredients_taxonomy


@async_cache(maxsize=1)
async def get_units_taxonomy() -> taxonomy.Taxonomy:
    """Get the units taxonomy from Open Food Facts API.

    The units taxonomy is not (yet) exposed as a ``TaxonomyType`` by the
    openfoodfacts SDK, so we download and cache it manually, reusing the same
    download/cache helpers as :func:`taxonomy.get_taxonomy`.
    """
    from openfoodfacts import Flavor
    from openfoodfacts.utils import URLBuilder, download_file, should_download_file

    environment = off_env_setting(get_settings().openfoodfacts_env)
    url = f"{URLBuilder.static(Flavor.off, environment)}/data/taxonomies/units.full.json"
    cache_dir = get_settings().cache_dir
    taxonomy_path = cache_dir / "off-unit.json"

    def _load_or_download() -> taxonomy.Taxonomy:
        # Reuse the SDK caching logic: only (re)download when the cached file
        # is missing (we keep download_newer=False for parity with the other
        # taxonomy fetchers and to avoid a HEAD request on every call).
        if not should_download_file(url, taxonomy_path, force_download=False, download_newer=False):
            return taxonomy.Taxonomy.from_path(taxonomy_path)
        cache_dir.mkdir(parents=True, exist_ok=True)
        download_file(url, taxonomy_path)
        return taxonomy.Taxonomy.from_path(taxonomy_path)

    return await asyncio.to_thread(_load_or_download)


@async_cache(maxsize=1)
async def get_labels_taxonomy() -> taxonomy.Taxonomy:
    """Get the labels taxonomy from Open Food Facts API"""
    labels_taxonomy = await asyncio.to_thread(
        taxonomy.get_taxonomy,
        taxonomy.TaxonomyType.label,
        cache_dir=get_settings().cache_dir,
    )
    return labels_taxonomy


@async_cache(maxsize=1)
async def get_countries_taxonomy() -> taxonomy.Taxonomy:
    """Get the countries taxonomy from Open Food Facts API"""
    countries_taxonomy = await asyncio.to_thread(
        taxonomy.get_taxonomy, taxonomy.TaxonomyType.country, cache_dir=get_settings().cache_dir
    )
    return countries_taxonomy


@async_cache(maxsize=1)
async def get_languages_taxonomy() -> taxonomy.Taxonomy:
    """Get the languages taxonomy from Open Food Facts API"""
    languages_taxonomy = await asyncio.to_thread(
        taxonomy.get_taxonomy, taxonomy.TaxonomyType.language, cache_dir=get_settings().cache_dir
    )
    return languages_taxonomy


def _node_chain(node: taxonomy.TaxonomyNode) -> list[taxonomy.TaxonomyNode]:
    """Return the node followed by all its parents (closest first)."""
    return [node, *node.get_parents_hierarchy()]


def _property_value(node: taxonomy.TaxonomyNode, prop: str) -> Optional[str]:
    """Read a code property from a taxonomy node.

    Taxonomy properties are stored as language -> value dicts (e.g.
    `{"en": "25525"}`); we return the value, preferring English then any.
    """
    raw = node.properties.get(prop)
    if raw is None:
        return None
    if isinstance(raw, dict):
        value = raw.get("en") or next(iter(raw.values()), None)
        return str(value) if value is not None else None
    return str(raw)


def _walk_up_numeric_property(nodes: Iterable[taxonomy.TaxonomyNode], prop: str) -> Optional[float]:
    """Read a numeric property from a node chain, returning the first match.

    Walks ``nodes`` (closest first, as produced by :func:`_node_chain`)
    and returns the property as a positive float from the first node that
    defines it. Returns ``None`` when no node in the chain has a parseable
    positive value.
    """
    for node in nodes:
        raw = _property_value(node, prop)
        if raw is None:
            continue
        try:
            value = float(raw)
        except (ValueError, TypeError):
            continue
        if value > 0:
            return value
    return None


@async_cache(maxsize=1)
async def origins_by_country_code() -> dict[str, str]:
    """Get a dict mapping 2-letter country codes to the corresponding origin id

    We also add children
    """
    origins_taxonomy = await get_origins_taxonomy()
    values = [
        (origin, _property_value(origin, "country_code_2"))
        for origin in origins_taxonomy.iter_nodes()
    ]
    country_to_origins = {
        country_code.upper(): origin for origin, country_code in values if country_code
    }
    return {country_code: origin.id for country_code, origin in country_to_origins.items()}


@async_cache(maxsize=1)
async def origin_to_country_origin() -> dict[str, str]:
    """Get a dict mapping origin id to the corresponding country origin id"""
    country_origins = await origins_by_country_code()
    result = {origin_id: origin_id for origin_id in country_origins.values()}
    # add children
    origins_taxonomy = await get_origins_taxonomy()
    for origin_id in list(result.keys()):
        try:
            origin_node = origins_taxonomy[origin_id]
        except KeyError:
            continue
        for child in origin_node.get_children_hierarchy():
            result[child.id] = origin_id
    return result


@async_cache(maxsize=1)
async def languages_by_code() -> dict[str, str]:
    languages_taxonomy = await get_languages_taxonomy()
    _iter = (
        (_property_value(node, "language_code_2"), node.id)
        for node in languages_taxonomy.iter_nodes()
    )
    return {code: node_id for code, node_id in _iter if code is not None}


async def warmup(lang: str) -> None:
    """Pre-populate the lang-independent OpenFoodFacts caches.

    ``lang`` is accepted for a uniform warmup signature but ignored: all caches
    here are language-independent. The calls are split in dependency phases so
    derived caches (``origins_by_country_code``, ``origin_to_country_origin``,
    ``languages_by_code``) run only after the taxonomies they rely on.

    Independent calls within a phase run concurrently via :func:`gather_warmup`,
    and each call is individually fault-tolerant (see ``api.warmup``).
    """
    # Lazy import breaks the otherwise circular dependency with api.warmup
    # (this module is imported by api.warmup at load time).
    from api.warmup import gather_warmup

    # Phase 1: independent leaf taxonomy fetches (each downloads once).
    await gather_warmup(
        lang,
        {
            "off.get_origins_taxonomy": get_origins_taxonomy(),
            "off.get_ingredients_taxonomy": get_ingredients_taxonomy(),
            "off.get_units_taxonomy": get_units_taxonomy(),
            "off.get_labels_taxonomy": get_labels_taxonomy(),
            "off.get_countries_taxonomy": get_countries_taxonomy(),
            "off.get_languages_taxonomy": get_languages_taxonomy(),
        },
    )
    # Phase 2: derived caches built from phase-1 taxonomies (independent of each other).
    await gather_warmup(
        lang,
        {
            "off.origins_by_country_code": origins_by_country_code(),
            "off.languages_by_code": languages_by_code(),
        },
    )
    # Phase 3: depends on origins_by_country_code (hence after phase 2).
    await gather_warmup(lang, {"off.origin_to_country_origin": origin_to_country_origin()})
