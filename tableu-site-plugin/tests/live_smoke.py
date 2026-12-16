"""Opt-in read-only smoke: private getSessionInfo cURL on stdin; no credential storage.

Run with the plugin dependency environment. Never pass the capture as an argument
or store it in a file. This exercises packaged CLI/transport, not native-keyring
persistence or installed-host skill discovery. No SQL, editor, run or save calls.
"""
import contextlib
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/tableu-site/scripts"))
import tableu_auth as auth
import tableu_api as cli
import tableu_client as client


def main():
    captured = {}
    try:
        source = sys.stdin.read(auth.MAX_IMPORT + 1)
        if len(source) > auth.MAX_IMPORT:
            raise auth.ApiError("Capture exceeds its size limit.")
        with patch.object(client, "save_connection", side_effect=lambda value: captured.update(value)):
            client.import_session(auth.parse_curl(source), auth.site_location(auth.DEFAULT_SITE)[1])
        results = []
        for args in (["status", "--verify"], ["projects", "--limit", "1"], ["flows", "--limit", "1"]):
            output, errors = io.StringIO(), io.StringIO()
            with patch.object(cli, "load_connection", return_value=captured), \
                    contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                code = cli.main(["--site", captured["site_content_url"], *args])
            if code:
                print(errors.getvalue(), file=sys.stderr, end="")
                return code
            result = json.loads(output.getvalue())
            summary = {"command": args[0], "exit_code": code}
            if args[0] == "status":
                summary["verified"] = result.get("verified", False)
            else:
                envelope = result.get("result", result)
                items = envelope.get("projects" if args[0] == "projects" else "flows", [])
                summary["returned_count"] = len(items)
                summary["total_count"] = envelope.get("totalCount")
            results.append(summary)
        print(json.dumps({"read_only_smoke": results, "credentials_persisted": False}))
        return 0
    except auth.ApiError as error:
        print(json.dumps(error.as_dict()), file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({"error": "Unexpected response/input; capture was not persisted."}), file=sys.stderr)
        return 1
    finally:
        captured.clear()


if __name__ == "__main__":
    sys.exit(main())
