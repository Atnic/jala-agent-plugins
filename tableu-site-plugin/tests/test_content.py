import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock
import zipfile

from support import FLOW, WRAPPER
import tableu_auth as auth
import tableu_content as content


class ContentTests(unittest.TestCase):
    def test_data_query_is_bounded_and_uses_datasource_luid(self):
        client = MagicMock()
        content.data_query(client, FLOW, {"fields": [{"fieldCaption": "Example"}]})
        body = client.request.call_args.args[2]
        self.assertEqual(body["options"], {"rowLimit": 5})
        self.assertEqual(body["datasource"]["datasourceLuid"], FLOW)
        with self.assertRaises(auth.ApiError): content.data_query(client, FLOW, {"fields": [{}]}, 0)

    def test_archive_inspection_reads_only_flow_member_and_preserves_unicode(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as z:
            z.writestr("flow", json.dumps(WRAPPER["loomDoc"]))
            z.writestr("private.xlsx", b"not-read")
        self.assertEqual(content.published_document(buffer.getvalue()), WRAPPER["loomDoc"])

    def test_export_never_overwrites_without_explicit_request(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"export.tfl"
            content.write_private(path, b"one")
            with self.assertRaises(auth.ApiError):content.write_private(path, b"two")
            self.assertEqual(path.read_bytes(), b"one")
