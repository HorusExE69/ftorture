from .light_spellbook import light_spell_allowed_ingredients


def validate_ingredients(ingredients: str) -> str:
    lowered = ingredients.lower()
    for item in light_spell_allowed_ingredients():
        if item in lowered:
            return f"{ingredients} - VALID"
    return f"{ingredients} - INVALID"
