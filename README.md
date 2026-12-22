# tutor-contrib-learning-paths

Tutor plugin for Learning Paths. It replaces the hand-copied `plugins/learning-paths.py` files, so every
site (demo, Eclipse, ...) uses the same code and only differs by config.

| Piece | Repo | What it does |
|---|---|---|
| Backend | `Abstract-Tech/learning-paths-plugin` (installed by this plugin, `LEARNING_PATHS_API_PIP_REQUIREMENT`, pinned to a git tag) | Learning path models and API |
| MFE | `Abstract-Tech/frontend-app-learning-paths` | The learning paths pages (registered here as MFE app `learning-paths`, port 2100, git tag `v0.4.0`) |
| This plugin | `tutor-contrib-learning-paths` | Registers the MFE, sets `LEARNING_PATH_URL`, and adds the optional header link |

## Install

```bash
pip install "git+https://github.com/Abstract-Tech/tutor-contrib-learning-paths.git@v0.1.0"
tutor plugins enable learning-paths
tutor config save
```

Remove any old `plugins/learning-paths.py` file first: it uses the same plugin name.
Then rebuild the `openedx` and `mfe` images.

## Settings

Override with `tutor config save --set NAME=value`.

| Setting | Default | Meaning |
|---|---|---|
| `LEARNING_PATHS_API_PIP_REQUIREMENT` | `git+https://github.com/Abstract-Tech/learning-paths-plugin.git@v0.5.0` | Backend installed into the openedx image (change the tag to update) |
| `LEARNING_PATHS_ALLOW_SELF_UNENROLLMENT` | `true` | Learners may leave a path |
| `LEARNING_PATHS_CERTIFICATES_ENABLED` | `false` | Show the "Certificate" info on the path page. Turn on only when a certificate plugin is configured |
| `LEARNING_PATHS_HEADER_LINK` | `false` | Add a "Learning paths" link to the MFE headers. Keep `false` when the theme already has one (demo's Indigo) to avoid a duplicate. Eclipse sets `true` |
| `LEARNING_PATHS_PARAGON_THEME_URLS` | empty | Optional `MFE_CONFIG["PARAGON_THEME_URLS"]` (demo uses `{}`) |

`LEARNING_PATH_URL` is set to `http://<MFE_HOST>:2100/learning-paths/` in dev and `https://<MFE_HOST>/learning-paths/` in production.

## Header link (slots used)

The link is added with upstream plugin slots, no MFE fork changes. Each slot is registered under its id and its legacy alias.

| MFE | Slot | Widget |
|---|---|---|
| learning-paths | `header_desktop_main_menu.v1` | plain nav link |
| catalog | `header_desktop_main_menu.v1` | plain nav link |
| learner-dashboard | `header_desktop_main_menu.v1` | plain nav link |
| all three | `header_mobile_main_menu.v1` | plain nav link |
| all three | `header_desktop_user_menu.v1` / `header_mobile_user_menu.v1` | menu item (above "Logout") |

The widgets render nothing unless `LEARNING_PATHS_HEADER_LINK` is true. The link target is `LEARNING_PATH_URL`.
The flag is read at runtime from the MFE config, so changing it needs an LMS restart, not an MFE rebuild.

## Dev

`tutor mounts add` the `frontend-app-learning-paths` and `learning-paths-plugin` folders. For the MFE dev
container set `PUBLIC_PATH=/learning-paths/` in `env/dev/docker-compose.override.yml`, otherwise the
mfe-extensions placeholder path makes the page load blank.

## If a course is renamed

- **Display name only** (Studio -> Schedule & Details -> Course name): nothing to do. A learning path step stores the
  course *key*, not the name, so the new name shows up on its own (tested locally).
- **Course key** (org / number / run): Open edX cannot edit a key. Create a re-run or a new course, then in the learning
  path (Django admin or the Edit page) remove the old step and add the new key with the same order and weight.
  Learner progress does not carry over to the new key.
