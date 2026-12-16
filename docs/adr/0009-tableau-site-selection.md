# Select Tableau sessions by actual site content URL

Tableu Site Plugin supports multiple saved Cloud sites. The selector is
`--site <content-url>`, for example `--site dwiwahyu-dc8998a770`, matching the
`#/site/<content-url>/...` URL and `getSessionInfo.site.urlName` exactly.
Every session/remote command selects its site explicitly. Local contract
discovery, runtime setup and saved-site listing need no selector.

Keep one versioned native credential registry keyed by these actual content
URLs. Each entry retains its origin, site LUID/numeric ID and expiring session/
XSRF pair. Site listing exposes public metadata only. Refresh and removal affect
the selected entry, and a missing/expired site never redirects to another entry.
Retain per-request session-to-site verification and URL/payload site scoping.

The original single-site native value stays readable under its actual content
URL. On the next successful save, preserve it while writing the versioned
registry. Local advisory locks serialize read/modify/write; verify native
read-back and restore the previous value on failure. Credentials remain solely
in the OS secret store; the local lock file contains no session material.

One content URL identifies one saved origin. An import with that content URL
on a different origin stops rather than silently replacing the target. Explicit
removal permits replacement. Duplicate content URLs across different pods would
need a separate disambiguation design.

Saving independent entries establishes local isolation, not live session
independence after browser site switching. Verify that behavior with two real
sites before claiming it; refresh only the failed site's login when needed.
