# Explicit workflow execution

Commands use `<PY>` and `<API>` resolved by the `tableu-site` skill.
Bind output IDs and observed run IDs to the selected actual `<SITE>` throughout.

Read only for a user-requested run or run-status investigation. Workflow output
execution writes its configured destinations; data inspection or SQL preview
does not require it. Setup does not authorize an output run.

Resolve the numeric flow ID, inspect `flow` and `flow-outputs`, and select the
intended output steps. A dry run validates membership, run permission, current
activity and the reviewed request without submitting it:

```bash
<PY> <API> --site <SITE> flow-run --flow-id 373165 --output-step 364991
```

When the user has requested that execution, use the same selection:

```bash
<PY> <API> --site <SITE> flow-run --flow-id 373165 --output-step 364991 --execute --wait --timeout 180
<PY> <API> --site <SITE> flow-status --flow-id 373165 --run-id <observed-run-id>
```

Repeat `--output-step` for several chosen outputs. `--all-outputs` is an explicit
alternative, not the default. Version 0.1.0 supports full runs without flow
parameter overrides; incremental and parameterized runs remain unsupported.
The helper refuses to start another run if a current one is pending/running.
The inspected client enum uses `PENDING`, `INPROGRESS`, `SUCCESS`, `FAILED`
and `CANCELLED` (Vizportal module 105227). Unknown statuses block a new submission
and are never reported as completed. The live execution proof observed pending
and failed states; other states have offline coverage.

The verified private contract is `POST runFlowOnOutputSteps` with flow/output
IDs, per-output `isIncremental:false`, and `parameterParams:[]`. The native
acknowledgment can be HTTP 200 with empty `result`; it means neither finished
nor successful. Polling shows run/output status and source errors. The selected
Test flow previously queued successfully but failed on its saved Odoo source
credentials; old published output remained readable. Reading that data did not
establish a successful refresh.

Only one submission is sent. A timeout/lost acknowledgment, failed status read,
or ambiguous concurrent runs requires server-state reconciliation before any
repeat. Newly observed run IDs are candidates; the private acknowledgment does
not conclusively correlate the caller's run when someone submits concurrently.
Status retrieval currently reads the latest run; if a newer run supersedes the
requested one, use the site's Jobs view/read contracts rather than submitting
again. `--wait` stops at the timeout and can return an incomplete run; it does
not cancel it. CLI exit 2 indicates a reported failed/canceled workflow.

Do not repair stored source credentials or change output definitions merely to
make a run pass. Such changes require their own user request and verified
contract. Current connection-update routes and arbitrary run/retry commands are
excluded from the generic read interface.
