"""Learning entry-point checks around unchanged Core services."""


def checked_properties(properties):
    # Core creates service metadata in memory after reading the original
    # profile. Such keys must never be authored in the selected properties file.
    if any(str(key).startswith('_') for key in properties):
        raise ValueError('Learning authentication profiles must not contain reserved internal properties')
    return properties


def checked_config(config):
    properties = getattr(config.get('auth'), 'properties', None)
    if isinstance(properties, dict):
        checked_properties(properties)
    return config


def safe_filename(value):
    if not isinstance(value, str) or not value or any(ord(char) < 32 or ord(char) == 127 or char in '"\\' for char in value):
        raise ValueError('Learning upload filenames must not contain quotes, backslashes or control characters')
    return value


class CorePropertiesGuard:
    """Use a Core provider's existing functions with a strict raw-file reader."""
    def __init__(self, core):
        self.core = core

    def __getattr__(self, name):
        return getattr(self.core, name)

    def read_properties(self, *args, **kwargs):
        return checked_properties(self.core.read_properties(*args, **kwargs))
