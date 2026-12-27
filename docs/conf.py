from __future__ import annotations

import re
import sys
from html import escape
from pathlib import Path
from typing import Any

from sphinx import addnodes


def skip_pydantic_members(
    app: Any,
    what: str,
    name: str,
    obj: Any,
    skip: bool,
    options: Any,
) -> bool:
    hidden_members = {
        "__init__",
        "bind",
        "construct",
        "copy",
        "dict",
        "from_orm",
        "json",
        "parse_file",
        "parse_obj",
        "parse_raw",
        "schema",
        "schema_json",
        "update_forward_refs",
        "validate",
        "model_construct",
        "model_copy",
        "model_dump",
        "model_dump_json",
        "model_json_schema",
        "model_parametrized_name",
        "model_post_init",
        "model_rebuild",
        "model_validate",
        "model_validate_json",
        "model_validate_strings",
    }

    hidden_prefixes = (
        "model_",
        "__pydantic_",
        "_",
    )

    if name in hidden_members:
        return True

    if name.startswith(hidden_prefixes):
        return True

    return skip


# -- Path setup ---------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

sys.path.insert(0, str(SRC))

from pymax import __version__  # noqa: E402

# -- Project information -----------------------------------------------------

project = "PyMax"
author = "ink-developer"
copyright = "2026, ink-developer"

release = __version__


# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx_copybutton",
]

templates_path = ["_templates"]

autosummary_generate = True

exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
]

language = "ru"

# -- Autodoc -----------------------------------------------------------------

autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
    "private-members": False,
    "special-members": False,
    "member-order": "bysource",
    "exclude-members": (
        "dict,json,parse_obj,parse_raw,schema,schema_json,"
        "copy,construct,from_orm,update_forward_refs,validate,"
        "model_dump,model_dump_json,model_validate,model_validate_json,"
        "model_validate_strings,model_json_schema,model_construct,"
        "model_copy,model_rebuild,model_post_init,model_parametrized_name"
    ),
}


autodoc_typehints_format = "short"
autodoc_member_order = "bysource"
autodoc_typehints = "description"
autodoc_class_signature = "mixed"
# -- Napoleon ----------------------------------------------------------------

napoleon_google_docstring = True
napoleon_numpy_docstring = False
napoleon_include_init_with_doc = True
napoleon_include_private_with_doc = False
napoleon_include_special_with_doc = False
napoleon_use_param = True
napoleon_use_rtype = True

# -- Intersphinx -------------------------------------------------------------

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# -- HTML --------------------------------------------------------------------

# html_theme = "shibuya"
html_theme = "furo"

html_title = "PyMax"
html_static_path = ["_static"]

pygments_style = "friendly"
pygments_dark_style = "monokai"

html_theme_options = {
    "sidebar_hide_name": False,
    "navigation_with_keys": True,
}


def fix_viewcode_backlinks(
    app: Any,
    pagename: str,
    templatename: str,
    context: dict[str, Any],
    doctree: Any,
) -> None:
    if not pagename.startswith("_modules/") or "body" not in context:
        return

    module = pagename.removeprefix("_modules/").replace("/", ".")
    objects = {
        name: (docname, anchor)
        for name, _, _, docname, anchor, _ in app.env.get_domain("py").get_objects()
    }

    def replace_link(match: re.Match[str]) -> str:
        fullname = f"{module}.{match[2]}"
        target = objects.get(fullname)
        if target is None:
            # Autodoc records canonical aliases for classes, but not methods.
            parent, _, member = fullname.rpartition(".")
            if parent in objects:
                _, anchor = objects[parent]
                target = objects.get(f"{anchor}.{member}")
        if target is None:
            return match[0]
        docname, anchor = target
        uri = app.builder.get_relative_uri(pagename, docname)
        return f'{match[1]}{escape(uri)}#{escape(anchor)}"'

    # Viewcode assumes one public module name per source module. Our public
    # aliases span pymax, pymax.auth and pymax.dispatch; use the canonical
    # Python-domain target to retain each object's actual documented anchor.
    context["body"] = re.sub(
        r'(<div class="viewcode-block" id="([^"]+)">\n<a class="viewcode-back" href=")[^"]+"',
        replace_link,
        context["body"],
    )


def resolve_type_references(app: Any, doctree: Any) -> None:
    """Link type parameters shared by several modules to their common definitions."""
    for ref in doctree.findall(addnodes.pending_xref):
        if ref.get("refdomain") != "py":
            continue
        target = ref["reftarget"]
        name = target.rsplit(".", 1)[-1]
        if target in {"type", "builtins.type"}:
            # Avoid a suffix match against model attributes called "type".
            ref["reftarget"] = "type"
            ref.attributes.pop("refspecific", None)
        elif name in {"ClientT", "ClientT_contra", "EventT", "_EventT"}:
            ref["reftarget"] = name.lstrip("_").removesuffix("_contra")
        elif target == "BaseClient":
            ref["reftarget"] = "pymax.base.BaseClient"
        elif target == "~P":
            ref["reftarget"] = "pymax.integrations.dishka.P"


def setup(app: Any) -> None:
    app.connect("doctree-read", resolve_type_references)
    app.connect("autodoc-skip-member", skip_pydantic_members)
    app.connect("html-page-context", fix_viewcode_backlinks)
