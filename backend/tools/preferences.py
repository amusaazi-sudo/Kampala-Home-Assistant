from typing import Literal

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from memory import save_preference

PreferenceKey = Literal[
    "budget_ugx", "preferred_areas", "listing_type", "bedrooms", "property_type", "notes"
]


@tool
def remember_preference(key: PreferenceKey, value: str, config: RunnableConfig) -> str:
    """Save a lasting home-search preference so it is remembered in future sessions.

    Use this when the user states a preference they would want kept, e.g.
    "my budget is 1.5 million", "I prefer Ntinda or Kira", "I want to rent".
    Do NOT save income, phone numbers, names or other personal details.
    - key: which preference this is
    - value: the preference in short form, e.g. "1500000" or "Ntinda, Kira"
    """
    user_id = config.get("configurable", {}).get("user_id", "guest")
    value = value.strip()[:200]  # keep stored values short
    if not value:
        return "Nothing saved: the value was empty."
    save_preference(user_id, key, value)
    return f"Saved preference {key} = {value}"