# JALA App device sign-in

The Codex and Claude Code plugin signs users into production JALA through a JALA-hosted service with start, poll, and refresh operations. JALA's existing OAuth Device Code flow requires a confidential client, so the hosted service holds the client secret. The plugin stores the signed-in user's tokens in the OS credential store and calls JALA REST directly under that user's permissions.
