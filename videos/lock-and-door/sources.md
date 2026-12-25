# Sources: lock-and-door

Two sources: `examples/ledgerly/` in this repo (a fictional code base; no customer is real), read at commit 13237fc on
2026-12-24, and how a pin-tumbler lock works, from Wikipedia's *Pin tumbler lock*
(https://en.wikipedia.org/wiki/Pin_tumbler_lock), read the same day.

## Terms

| Said | Means | In the source |
|---|---|---|
| pin, cut in two | A key pin and a driver pin, one on the other | key pin, driver pin |
| the gap | The line between the barrel and the case around it | shear point, shear line |
| the barrel | The part that turns | plug |
| token | The session token in the `authorization` header | `verifySession(req.headers.authorization)` |
| company | A customer's organization | `orgId`, `org_id` |

## Claims

| Claim | Source |
|---|---|
| Springs push the pins down across the gap, so the barrel cannot turn | [read] Wikipedia, *Design* |
| The right key lifts each pin so that every cut meets the gap, and the barrel turns | [read] same. In the shot each pin rides the drawn key's own edge (`blender/place.py`, `key_edge`), so the heights are computed, not posed |
| The lock has five pins | [read] Wikipedia, *Design*: "typically five or six". The video says it of the lock it shows |
| Ledgerly's API stops a request with no valid session | [read] `api/middleware/auth.js` lines 6 to 7 (status 401) |
| A valid session gives the user and their organization | [read] same file, line 8 |
| Opening one invoice looks it up by its number and never checks the organization, so any signed-in user can open any company's | [read] `api/routes/invoices.js` lines 13 to 18; `docs/threat-model.md` F-1 |
| Invoice 1042 is organization 7's and invoice 1043 is organization 31's | [read] `logs/access-sample.log` |
| The fix is to ask for the caller's organization too | [inferred] The list route already does: `api/routes/invoices.js` line 10. The line shown is a proposal and is labelled so; it is not in the code |

| With the condition, company 7's request for 1043 comes back not found | [inferred] The query finds no row, and `api/routes/invoices.js` line 16 answers 404 |
| Every route needs the check; one missed leaves a hole | [read] The status route has the same hole today: `api/routes/invoices.js` lines 20 to 23 |
| A customer signs in, then opens another company's invoice; no password was stolen | [inferred] What the two rows above allow. A made-up customer of a made-up service |

## Left out, and why

- Lock picking, and what else a lock can hold: another video.

## The 3D shots

Made in this repo by `blender/*.py` (Blender, no outside models, textures or photos).
