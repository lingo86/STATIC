"""
Component renderer registry.

Auto-discovers renderer modules in this package.
Each module must expose:
    COMPONENT_NAME  : str           — matches data-component attribute
    extract(html)   : str -> dict   — parse fragment inner HTML into data
    render(data)    : dict -> str   — render data dict to fragment inner HTML

Adding a new component = drop a new .py file in this directory.
"""

import importlib
import os
import pkgutil

_REGISTRY = {}


def _discover():
    pkg_dir = os.path.dirname(__file__)
    for _finder, name, _ispkg in pkgutil.iter_modules([pkg_dir]):
        if name.startswith("_"):
            continue
        mod = importlib.import_module(f".{name}", __package__)
        comp_name = getattr(mod, "COMPONENT_NAME", None)
        if comp_name:
            _REGISTRY[comp_name] = mod


_discover()


def get_renderer(component_name):
    """Return the renderer module for the given component, or None."""
    return _REGISTRY.get(component_name)


def list_components():
    """Return list of registered component names."""
    return sorted(_REGISTRY.keys())
