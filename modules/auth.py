"""Helpers for the optional Google sign-in (Streamlit's built-in OpenID Connect support)."""

REQUIRED_KEYS = ("client_id", "client_secret", "redirect_uri", "cookie_secret", "server_metadata_url")


def auth_is_configured(secrets) -> bool:
    """True only if .streamlit/secrets.toml has a complete [auth] section (no placeholder values)."""
    try:
        section = secrets["auth"]
        values = [str(section.get(key, "")).strip() for key in REQUIRED_KEYS]
    except Exception:
        return False
    return all(values) and not any("YOUR_" in v.upper() for v in values)


def identity_from_user(user):
    """Return {"name", "email", "picture"} for a signed-in st.user object, else None."""
    try:
        if not getattr(user, "is_logged_in", False):
            return None
        name = user.get("name") or user.get("email") or "Signed-in user"
        return {"name": str(name), "email": str(user.get("email") or ""), "picture": user.get("picture")}
    except Exception:
        return None
