---
audited: 2026-11-24
jala-web: 1acd44a45
---

# Contact

A business party: supplier, buyer, employee or other.

- **Routes:** `/api/contacts[/{id}]`, `/api/vendors[/{id}]`, `/api/customers[/{id}]`, all on the same records: `/vendors` lists and creates contacts with `vendor: true`, `/customers` with `customer: true`. One contact can be both.
- **Who sees it:** a new contact is linked to every farm the requester belongs to, so all members of those farms see and edit it. A contact with no farm link is shared with every user.
- Orders take a contact as `vendor_id` or `customer_id`; pick from `/vendors` or `/customers`.
- Deleting a contact a farm user created fails with a server error. Delete is **confirm**.

## Fields

- `name`: company or display name.
- `person`: contact person.
- `phone`: phone number, stored in international form (`+62…`); `phone_country` is its two-letter country, `ID` by default, and a number starting with `+` sets it.
- `region_id`: province/city, from [Reference Data](reference-data.md).
- `address`: street address.
- `customer`, `vendor`, `employee`, `other`: `true` for a buyer, supplier, farm employee or any other party; `/vendors` and `/customers` set their own flag.
