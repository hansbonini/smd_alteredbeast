"""Package names loaded from their modules when first used.

    _MODULES = {"macros": ("Macro", "verify"), "structs": ("verify as verify_struct",)}
    __getattr__, names = on_demand(__name__, _MODULES)

A package that lists its names this way imports only what is asked of it, and
`tools.project.sync` can tell which modules a name needs. A name must not be
spelled like a submodule: importing that submodule would replace it.
"""

import sys
from importlib import import_module


def on_demand(package, modules):
    """The package's `__getattr__` and the list of names it serves."""
    home = {}
    for module, names in modules.items():
        for name in names:
            source, _, alias = name.partition(" as ")
            home[alias or source] = (module, source)

    def __getattr__(name):
        if name not in home:
            raise AttributeError(f"module {package!r} has no attribute {name!r}")
        module, source = home[name]
        value = getattr(import_module(f"{package}.{module}"), source)
        setattr(sys.modules[package], name, value)
        return value

    return __getattr__, list(home)
