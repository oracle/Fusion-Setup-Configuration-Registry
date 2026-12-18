"""Bind an approved activation to the effective ESS authentication profile."""

def check_approved_profile(approved: dict, effective_properties: dict, profile_key) -> None:
    """Use the same effective properties for this check and ESS dispatch."""
    expected_environment = approved.get("environment")
    if not expected_environment or expected_environment != effective_properties.get("environment"):
        raise ValueError("Approved environment differs from the selected ESS environment")
    expected_url = approved.get("rest_base_url", "").rstrip("/")
    if not expected_url or expected_url != effective_properties.get("restBaseUrl", "").rstrip("/"):
        raise ValueError("Approved origin differs from the selected ESS origin")
    if not approved.get("oauth_profile_fingerprint") or approved["oauth_profile_fingerprint"] != profile_key(effective_properties):
        raise ValueError("Approved OAuth profile differs from the selected ESS profile")
