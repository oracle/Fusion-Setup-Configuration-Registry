"""CAP-only business vocabulary. No target verification or authorization."""

CODES = frozenset({"ORA_EVERYONE", "ORA_CONTRIBUTORS"})
LABELS = {"ORA_EVERYONE": "Everyone (all catalog administrators)",
          "ORA_CONTRIBUTORS": "Contributors only"}
ALIASES = {
    "everyone": "ORA_EVERYONE",
    "everyone (all catalog administrators)": "ORA_EVERYONE",
    "all catalog administrators": "ORA_EVERYONE",
    "all catalog admins": "ORA_EVERYONE",
    "all catalog managers": "ORA_EVERYONE",
    "contributors": "ORA_CONTRIBUTORS",
    "contributors only": "ORA_CONTRIBUTORS",
    "only contributors": "ORA_CONTRIBUTORS",
}
ACCESS_NOTE = ("Visibility controls catalog-administrator viewing, not learner enrollment "
               "or permission to manage content. Contributor membership, functional "
               "privileges and central override access remain separate. No contributors "
               "are added by choosing either value; empty membership does not imply creator-only access.")


def contributor_free_warning(visibility):
    """Explain a root-only create, without asserting effective membership/access."""
    if visibility is None:
        return ("Warning: No contributors will be assigned by this CAP creation. "
                "Choose visibility before preparation. Your intended team receives no "
                "contributor membership through this load; contributors can be added later. "
                "Functional privileges and central overrides remain separate. Do not assume "
                "creator-only or universal management access.")
    if visibility not in CODES:
        raise ValueError("A canonical visibility choice is required")
    viewing = (
        "Everyone allows catalog-administrator viewing, subject to privileges; "
        "it does not grant management permission. "
        if visibility == "ORA_EVERYONE" else
        "Contributors-only viewing depends on contributor membership and privileges; "
        "this creation does not establish that access for your team. "
    )
    return ("Warning: No contributors will be assigned by this CAP creation. "
            "Your intended team will not receive contributor membership through this load. "
            + viewing + "Functional privileges and central-administrator overrides remain separate. "
            "Contributors can be added later; do not assume creator-only or universal management access.")


def normalize(value):
    """Map only unambiguous complete choices; never substring-match prose."""
    if not isinstance(value, str) or not value.strip() or len(value) > 200:
        raise ValueError("Choose Everyone (all catalog administrators) or Contributors only")
    key = " ".join(value.split()).casefold()
    codes = {code.casefold(): code for code in CODES}
    result = codes.get(key) or ALIASES.get(key)
    if result is None:
        raise ValueError("Visibility is unclear: choose Everyone (all catalog administrators) or Contributors only; learner access is separate")
    return result


def review(value):
    code = normalize(value)
    return {"input": value, "code": code, "label": LABELS[code], "access_note": ACCESS_NOTE}
