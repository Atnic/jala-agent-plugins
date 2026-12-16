"""Synthetic fixtures and the skill-script import path for offline tests."""
import json
from pathlib import Path
import sys
from unittest.mock import MagicMock

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/tableu-site/scripts"))

SITE = "11111111-1111-4111-8111-111111111111"
DRAFT = "22222222-2222-4222-8222-222222222222"
NODE = "33333333-3333-4333-8333-333333333333"
FLOW = "44444444-4444-4444-8444-444444444444"
CONNECTION = {"origin": "https://example.online.tableau.com", "site_content_url": "test",
              "site_luid": SITE, "site_id": "12345", "cookie": "workgroup_session_id=session-secret; XSRF-TOKEN=xsrf-secret",
              "xsrf_token": "xsrf-secret"}
SITE_RESULT = {"site": {"id": "12345", "luid": SITE, "urlName": "test"}}
WRAPPER = {"loomDoc": {"nodes": {NODE: {"name": "SQL input", "relation": {"query": "SELECT 1"}},
                                     "output": {"kind": "PublishExtract", "config": {"unchanged": True}}}},
           "displaySettings": {"positions": {}}, "metadata": {}, "svgThumbnail": "<svg/>"}
DRAFT_RESULT = {"metadata": {"draftLuid": DRAFT, "draftVersion": 7, "flowLuid": FLOW}, "doc": WRAPPER}


def transport(value, status=200, content_type="application/json"):
    response = MagicMock(status=status)
    response.headers = {"Content-Type": content_type}
    response.read.return_value = json.dumps(value).encode()
    opener = MagicMock()
    opener.open.return_value.__enter__.return_value = response
    return opener
