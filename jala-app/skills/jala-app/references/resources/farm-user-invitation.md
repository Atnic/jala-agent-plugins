---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Farm User Invitation

A pending invite for someone without a JALA account. When they register with that email, JALA turns it into a [Farm User](farm-user.md) with the invite's role, scope and ponds.

- **Routes:** `/api/farms/{farm}/farm_user_invitations[/{id}]`.
- Creating one emails the invitee; when the requester asks to invite them, proceed without a second yes after resolving the email, farm and role. One invite per email per farm.
- To invite, prefer `POST /api/farms/{farm}/farm_users` with `email`: it invites unknown emails and adds known ones. This route's `POST` also wants `user_id` and `farm_id` in the body, both capped at 255, so it fails for most farms.
- Deleting an invite withdraws it: **confirm**.
- Editing an invite changes `role_id`, `remark` or `email` only; it sends no new email.

## Fields

- `email`: invitee's email.
- `role_id`: farm role they get, from [Farm Role](farm-role.md).
- `state.scope`: data scope they get: `all`, `cultivation`, or `finance`.
- `state.pond_ids`: pond IDs on this farm they will reach; empty means all ponds. See pond-level access in [Farm User](farm-user.md).
- `user_id`: the inviter; JALA fills the requester when it is missing.
- `farm_id`: the [Farm](farm.md); set by JALA from the route.
- `remark`: free-text note.
