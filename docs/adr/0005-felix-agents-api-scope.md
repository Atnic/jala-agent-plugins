# Full Felix Agents API coverage across named connections

Extend the Felix Agent plugin with complete coverage of the supported Agents API for multiple named local and remote Felix connections. Each connection acts as an API Contact under that contact's permissions. This scope includes discovery, sessions, turns, events, files, environments, and published artifacts where the installed Felix release supports them.

The user chose full Agents API coverage over a conversations-and-tasks subset or additional Owner administration. Keep installation lifecycle and Owner administration in their existing workflows: an Agents API key cannot grant Owner authority or approve protected requests. Report unsupported operations according to the installed API rather than treating endpoint availability as permission to perform them.

Use a skill backed by a Python CLI, following the repository's local setup form and OS-native credential-store pattern. Each remote operation requires an explicit connection name rather than a saved default because the harness manages many installations. Keep credentials bound to the verified instance URL, with HTTPS for remote access and loopback HTTP for local installations.

Conversation helpers wait for a bounded period and return durable session/turn IDs when work continues. Session creation has no idempotency guarantee, and message admission returns no turn ID: retain submission receipts and idempotency keys, correlate against prior turn IDs, and report ambiguity when competing writers prevent a unique match. A wait timeout leaves execution running. Terminal turn status and its reply, rather than session idle or stream EOF, provide evidence for the harness's next step.
