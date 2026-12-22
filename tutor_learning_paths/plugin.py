import os
from glob import glob

import importlib_resources
from tutor import hooks
from tutormfe.hooks import MFE_APPS, PLUGIN_SLOTS

from .__about__ import __version__

########################################
# CONFIGURATION
########################################

hooks.Filters.CONFIG_DEFAULTS.add_items(
    [
        ("LEARNING_PATHS_VERSION", __version__),
        # Backend (models, API) installed into the openedx image: a public repo, so no token needed.
        # Override in config.yml to change the version (git tag).
        (
            "LEARNING_PATHS_API_PIP_REQUIREMENT",
            "git+https://github.com/Abstract-Tech/learning-paths-plugin.git@v0.5.0",
        ),
        ("LEARNING_PATHS_ALLOW_SELF_UNENROLLMENT", True),
        # Show the "Certificate" info on the path page. Turn on only once a certificate plugin is configured.
        ("LEARNING_PATHS_CERTIFICATES_ENABLED", False),
        # Add a "Learning paths" link to the header of the MFEs. Leave off when the theme already has
        # its own link (demo's Indigo does), otherwise the link shows twice.
        ("LEARNING_PATHS_HEADER_LINK", False),
        # Optional: value for MFE_CONFIG["PARAGON_THEME_URLS"] (demo sets "{}"). Empty = not set.
        ("LEARNING_PATHS_PARAGON_THEME_URLS", ""),
    ]
)

########################################
# MFE APP
########################################


@MFE_APPS.add()
def _add_learning_paths_mfe(mfes):
    # A custom MFE, not part of the official Open edX MFEs.
    mfes["learning-paths"] = {
        "repository": "https://github.com/Abstract-Tech/frontend-app-learning-paths.git",
        "port": 2100,
        "version": "v0.4.0",  # git tag of frontend-app-learning-paths; bump it with each release
    }
    return mfes


########################################
# PATCH LOADING
########################################

for path in glob(str(importlib_resources.files("tutor_learning_paths") / "patches" / "*")):
    with open(path, encoding="utf-8") as patch_file:
        hooks.Filters.ENV_PATCHES.add_item((os.path.basename(path), patch_file.read()))

########################################
# HEADER LINK (plugin slots)
########################################

# Each MFE uses a different slot id for its main menu, so register per MFE (like the other
# tutor-contrib header plugins). Every slot is registered under its id AND its legacy alias:
# the plugin framework uses only the last matching key, so an entry under one key alone can be
# silently ignored when another plugin registers under the alias.
# The widgets render nothing unless LEARNING_PATHS_HEADER_LINK is true (see the definitions patch).


def _insert(component, widget_id, priority):
    return f"""
          {{
            op: PLUGIN_OPERATIONS.Insert,
            widget: {{
              id: '{widget_id}',
              type: DIRECT_PLUGIN,
              priority: {priority},
              RenderWidget: {component},
            }},
          }}"""


_MAIN_MENU = {
    # mfe: main menu slot ids (desktop). All three headers use the main menu, next to the other nav links.
    "learning-paths": ["org.openedx.frontend.layout.header_desktop_main_menu.v1", "desktop_main_menu_slot"],
    "catalog": ["org.openedx.frontend.layout.header_desktop_main_menu.v1", "desktop_main_menu_slot"],
    "learner-dashboard": ["org.openedx.frontend.layout.header_desktop_main_menu.v1", "desktop_main_menu_slot"],
}
_MOBILE_MENU = ["org.openedx.frontend.layout.header_mobile_main_menu.v1", "mobile_main_menu_slot"]
# Priority 40 is below the default menu contents (50), so the item sits above "Logout", not after it.
_USER_MENU = [
    "org.openedx.frontend.layout.header_desktop_user_menu.v1",
    "desktop_user_menu_slot",
    "org.openedx.frontend.layout.header_mobile_user_menu.v1",
    "mobile_user_menu_slot",
]

# The headers hold plain nav-links ("Courses", "Discover New", ...), so we add a nav-link too,
# to follow the same design. LearningPathsNavButton (outlined) stays available for other MFEs.
_NAV_LINK_MFES = {"learner-dashboard", "learning-paths", "catalog"}

_slots = []
for _mfe, _slot_ids in _MAIN_MENU.items():
    _desktop = "LearningPathsNavLink" if _mfe in _NAV_LINK_MFES else "LearningPathsNavButton"
    _slots += [(_mfe, slot, _insert(_desktop, "learning_paths_nav_button", 60)) for slot in _slot_ids]
    _slots += [(_mfe, slot, _insert("LearningPathsNavLink", "learning_paths_mobile_nav_link", 60)) for slot in _MOBILE_MENU]
    _slots += [(_mfe, slot, _insert("LearningPathsMenuItem", "learning_paths_user_menu_item", 40)) for slot in _USER_MENU]

PLUGIN_SLOTS.add_items(_slots)
