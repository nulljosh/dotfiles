---
name: asc-popups
description: Clear every App Store Connect popup, badge and blocker (new agreements, expired web session, business terms, privacy, export compliance, availability) with the asc CLI, never the dashboard. Use for /asc-popups, "ASC popup", "accept the new agreement", "ASC is blocking me", "resolve the badges", or when an asc command fails on a pending agreement or an expired web session.
---

# asc-popups

Loop: run the steps top to bottom, fix what fails, then run the whole sweep again. Stop only when a full pass finds nothing left to fix, or what is left has no command (name it and the page). Report one line at the end.

1. **Session**: `asc web auth status`. If `authenticated:false`, follow `~/.agents/skills/apple-release/references/asc-web-relogin/PROCEDURE.md`.
2. **Agreements** (the popup that locks everything): `asc web agreements status`. For each id in `pendingAgreementIds`: `asc web agreements download --agreement-id ID --out /tmp/a.pdf`, then `asc web agreements accept --agreement-id ID --confirm`. Re-run status, `pending` must be `false`. Accepting is a legal act: do it only when the account holder (Joshua) already said yes to terms in this session, otherwise report the id and title and stop.
3. **Business terms** (Paid Apps, tax, banking): `asc web business --help`, read status. Report anything unsigned.
4. **Per app**: `asc status --app ID` for blockers, then `asc web privacy pull --app ID` (publish with `--confirm` if unpublished), `asc encryption` declarations for export compliance, `asc web apps availability create` for first-time availability, `asc web apps medical-device set --declared false` where true.
5. **Anything with no command** (a pure dashboard banner): say so, name the exact page, never open Chrome unprompted.

Known gaps: availability bootstrap 404s (2026-07), web sessions expire in hours.

## Banner playbook (seen 2026-11-25 on the Apps page)
- **Retention Messaging** (subscriptions promo): ignore. Nothing to do, no app uses subscriptions.
- **New Age Rating questions** (location sharing, dating): `asc age-rating --help`, set both to none/false per app. Required before the next submission, so do it for every app with a pending version.
- **AIGC Services Declaration** and **Security Assessment** (China mainland, due 2027-01-31): we don't distribute there. Drop CHN from availability (`asc pricing availability edit --app ID ...`) and the banners stop mattering. Same fix as the "unfulfilled compliance requirement" rejection, see memory `asc-china-compliance-block`.
- Banners are informational and dismissable, they never block by themselves. Only agreements and per-app errors block.

## Gotchas
- `asc age-rating edit --all-none` overwrites every answer, so never bulk it. `asc age-rating view` first, change only the new fields, and the location-sharing and dating questions are not in Apple's public API at all (checked `asc schema ageRatingDeclarations` 2026-11-25), so they are a dashboard step. Informational, none of the apps share location or do dating.
- Check CHN with `asc pricing availability territory-availabilities --app ID --paginate` before editing.
- Deleting an app (`asc web apps delete --dry-run` first): needs every territory off sale and no version in Rejected, Waiting, In Review or Metadata Rejected. `submissions-cancel` on a rejected submission does nothing, new versions and `versions delete` are blocked too. Recipe that works (2026-11-25): `asc review submit --app ID --version-id V --latest --confirm`, then `asc review submissions-cancel --id SUB --confirm` right away. The version goes DEVELOPER_REJECTED. Then `asc pricing availability remove-from-sale --app ID --confirm`, then uncheck "Make available in new territories" in the dashboard (Pricing and Availability; neither the API nor `asc web` can change it), then delete. If submit says a submission is UNRESOLVED_ISSUES, cancel that one first. Only for apps Joshua asked to delete.
