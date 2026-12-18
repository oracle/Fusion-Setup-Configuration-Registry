"""Instructor-only facade over unchanged Learning/Core session providers.

The private Core session provider binds the exact Data Loader rule modules;
public Run Book imports and Core factories remain untouched.
"""
import resource_load_session as _sessions
from learning_core import session_module

core = session_module()
hook = _sessions.hook


def __getattr__(name):
    return getattr(_sessions, name)
