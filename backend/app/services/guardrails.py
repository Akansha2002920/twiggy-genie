
def parse_allergens(allergens):
    """
    Convert the dataset's semicolon-separated allergens
    into a normalized list.
    """
    if not allergens:
        return None

    if isinstance(allergens, list):
        values = allergens
    else:
        values = allergens.replace(",", ";").split(";")

    normalized = [
        item.strip().lower()
        for item in values
        if item.strip()
    ]

    return normalized or None


def validate_diet(user, dish):
    """
    Enforce the user's dietary preference.
    """
    diet = user.diet.lower()
    veg_type = dish.veg_type.lower()

    if diet == "veg" and veg_type != "veg":
        raise ValueError(
            "This dish does not meet your vegetarian preference."
        )

    if diet == "jain":
        if veg_type != "veg" or not dish.jain_friendly:
            raise ValueError(
                "This dish is not suitable for your Jain preference."
            )

    if diet == "eggetarian" and veg_type == "nonveg":
        raise ValueError(
            "Non-vegetarian dishes are not allowed "
            "for your eggetarian preference."
        )


def validate_allergens(user, dish):
    """
    Block dishes containing user allergens.

    If allergen information is missing, do not assume
    the dish is safe for a user with declared allergies.
    """
    user_allergens = user.allergens or []

    if not user_allergens:
        return

    dish_allergens = parse_allergens(dish.allergens)

    if dish_allergens is None:
        raise ValueError(
            "Allergen information is unavailable for this dish. "
            "It cannot be safely added to your cart."
        )

    conflicts = (
        set(item.lower() for item in user_allergens)
        & set(dish_allergens)
    )

    if conflicts:
        raise ValueError(
            "This dish contains your declared allergen(s): "
            + ", ".join(sorted(conflicts))
        )


def validate_dish_for_user(user, dish):
    """
    Run all food safety checks before adding a dish.
    """
    validate_diet(user, dish)
    validate_allergens(user, dish)

    return True
