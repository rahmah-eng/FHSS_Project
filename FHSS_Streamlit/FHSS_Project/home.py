"""home.py (Member 4) - the full-page animated background (same artwork as the HTML studio)."""
import os
from urllib.parse import quote

_DIR = os.path.dirname(os.path.abspath(__file__))
_HOME = open(os.path.join(_DIR, "home_scene.svg"), encoding="utf-8").read()
_DASH = open(os.path.join(_DIR, "dash_scene.svg"), encoding="utf-8").read()


def bg_css(dash=False):
    """Day scene for the home screen, the soft faded one behind the dashboard."""
    uri = "data:image/svg+xml;utf8," + quote(_DASH if dash else _HOME, safe="")
    return ("<style>.stApp{background:url(\"" + uri + "\") center bottom/cover no-repeat fixed #bfe3ef !important}"
            "[data-testid='stAppViewContainer'],[data-testid='stHeader']{background:transparent !important}</style>")
