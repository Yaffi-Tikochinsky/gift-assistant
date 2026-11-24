"""Critical fields (decision 1): what is known, from where, and what is missing. Pure code, no model.

Source order (decision 9): the message, then history with the recipient, then history
for the same occasion, then a default that is always shown as an assumption.
(The giver profile, source 4, is not built yet.)
"""

from datetime import date
from statistics import median

OCCASIONS = ["birthday", "holiday", "wedding", "housewarming", "graduation", "bar_mitzvah", "thanks", "anniversary", "other"]
DEFAULT_BUDGET = 200  # initial value, an assumption (docs/DESIGN.md, open questions)
# Facts that describe the person. Constraints are not here: they say what to avoid, not what they like.
ABOUT_KEYS = ["interests", "owns", "dislikes", "sizes"]


def next_birthday(profile, today):
    """Next birthday on or after today, or None if unknown or celebrated by the Hebrew calendar."""
    if not profile.get("birth_date") or profile.get("hebrew_calendar"):
        return None
    born = date.fromisoformat(profile["birth_date"])

    def in_year(year):
        try:
            return born.replace(year=year)
        except ValueError:  # Feb 29 in a non-leap year
            return date(year, 2, 28)

    this_year = in_year(today.year)
    return this_year if this_year >= today else in_year(today.year + 1)


def history_budget(gifts):
    """Median amount of the gifts that were not cancelled, or None."""
    amounts = [g["amount"] for g in gifts if g["status"] != "cancelled" and g["amount"] is not None]
    return median(amounts) if amounts else None


def resolve_fields(request, recipient, recipient_gifts, occasion_gifts, today):
    """Returns (values, missing).

    values: field -> {"value", "source"}; missing: list of critical fields that could not be filled.
    """
    values, missing = {}, []

    if request["occasion"]:
        values["occasion"] = {"value": request["occasion"], "source": "message"}
    else:
        missing.append("occasion")

    birthday = next_birthday(recipient, today) if request["occasion"] == "birthday" else None
    if request["event_date"]:
        values["event_date"] = {"value": request["event_date"], "source": "message"}
    elif birthday:
        values["event_date"] = {"value": birthday.isoformat(), "source": "computed:birth_date"}
    else:
        missing.append("event_date")

    if request["budget_max"] is not None:
        values["budget"] = {"value": request["budget_max"], "source": "message"}
    elif history_budget(recipient_gifts) is not None:
        values["budget"] = {"value": history_budget(recipient_gifts), "source": "history:recipient"}
    elif history_budget(occasion_gifts) is not None:
        values["budget"] = {"value": history_budget(occasion_gifts), "source": "history:occasion"}
    else:
        missing.append("budget")

    # Ask about the person only if there is neither a fact about them nor a requested style.
    has_facts = any(recipient[k] for k in ABOUT_KEYS) or request["new_facts"]
    if not has_facts and not request["style"]:
        missing.append("about")

    return values, missing


def fill_defaults(values, missing):
    """After the one round of questions (or "just suggest"): every missing field gets a default."""
    defaults = {
        "occasion": "other",
        "event_date": None,  # no date: delivery time is not checked
        "budget": DEFAULT_BUDGET,
        "about": None,  # suggestions are more general
    }
    filled = dict(values)
    for field in missing:
        filled[field] = {"value": defaults[field], "source": "default"}
    return filled
