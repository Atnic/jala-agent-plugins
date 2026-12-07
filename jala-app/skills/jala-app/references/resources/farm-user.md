---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm User

A person's membership in a farm: their role, data scope, and which ponds they reach.

- **Routes:** `/api/farms/{farm}/farm_users[/{id}]` (use this one); also `/api/farm_users[/{id}]` and `/api/users/{user}/farm_users[/{id}]` (a user's memberships across farms). Pending invites: [Farm User Invitation](farm-user-invitation.md).
- Every write changes someone's access. Resolve who, which farm, and the role or ponds before writing; proceed with the requested create or edit without a second yes.
- `POST` with `email` of a registered user adds them at once. With an email JALA doesn't know yet, it creates a [Farm User Invitation](farm-user-invitation.md) instead and emails that address.
- Only the farm route accepts `scope` and `pond_ids`; on the other two routes leave `scope` out.
- **Pond-level access:** `pond_ids` replaces the member's pond list on this farm. A list makes `pond_access_mode` `selected`: the member reaches only those ponds (plus ponds they create later). `[]` clears the list back to `all`. Owners always reach every pond. Removing a member also removes their pond list. Changing pond access needs an Owner or Admin on the farm.

## Fields

- `user_id` or `email`: the member; send one.
- `role_id`: the member's farm role, from [Farm Role](farm-role.md). Only a farm's Owner or Admin can add members.
- `scope`: data area: `all`, `cultivation`, or `finance`. Owner is always `all`, Feeder always `cultivation`. Changing it needs the farm Owner.
- `pond_ids`: pond IDs on this farm the member reaches; see above.
- `pond_access_mode`: `all` or `selected`; set by JALA.
- `remark`: free-text note.
- `state`: set by JALA; leave as is.
