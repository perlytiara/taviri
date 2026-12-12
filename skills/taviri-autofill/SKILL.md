---
name: taviri-autofill
description: Help the user invoke Taviri through native Mac or Android login prompts, including supported games. Use for an interactive password picker or a native provider readiness check.
---

# Taviri AutoFill

Use this handoff only for native sign-in or a readiness check. The user chooses the field,
destination and account. A bot cannot select a credential or finish the sign-in.

- On a Mac run `/usr/bin/python3 -I scripts/handoff.py check` relative to this skill folder.
  This checks the installed bundle locally. It cannot determine whether the user enabled
  Taviri in Settings, unlocked the vault or completed a fill.
- For an explicit request to sign in now, run `/usr/bin/python3 -I scripts/handoff.py request`
  once. A verified installation can start in the background. If the result is
  `select_field`, tell the user to focus the login field, invoke system Password AutoFill,
  select Taviri, confirm the destination, choose an account and press Fill. Stop for the user.
- If the build is missing, unverified or unavailable, explain the result once. A Mac
  provider needs an Apple-provisioned build. For a website the user may use their
  existing Taviri browser extension. Do not retry automatically.
- On Android the user enables Taviri in Autofill and, where available, password providers.
  Ask them to select the field and the system suggestion. BillBoss and Discord need a
  matching app certificate and website delegation. A game must expose a system text
  control or login sheet. When no eligible field exists, stop.

The helper accepts only a verb. Never send it a URL, item ID, account name, code or
secret. Keep the picker, vault and sign-in contents out of chat, screenshots,
logging and other agents. Do not enumerate accounts, inspect session state, request
codes, synthesize input, change permissions or submit the form. Report only the local
readiness or handoff result. No model call, poller or notification is needed.
