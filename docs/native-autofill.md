# Login prompts in apps and games

Taviri uses the platform's password picker. Focus a supported login field or open the
app's login sheet, check the target and choose an account. There is no background typing
or screen scraping. The app or game controls which fields it exposes to the system.

These are source changes. The device checks below remain necessary before release.

| Platform | Supported request | Limits |
| --- | --- | --- |
| Android Autofill | Visible, focused native login forms. BillBoss and Discord can use an existing matching website login. | Requires an installed signing certificate and live credential delegation for each linked package. |
| Android Credential Manager | Password requests on Android 14 or newer, including a prompt that also offers passkeys. | The user must choose an account. The existing passkey verifier handles passkeys independently. |
| macOS Password AutoFill | One OS-provided domain or HTTPS service, or the recognized full Discord app identity on macOS 26.2 or newer. | Requires the provisioned Taviri desktop build, a running unlocked vault and an enabled provider. App names and ad hoc identities are insufficient. |
| Games | A native or virtual Android login control, or an Apple login sheet with a recognized service. | Canvas-only, protected or ambiguous targets receive no direct input. No game-specific website associations are added. |

## Android

Enable Taviri for autofill and, where available, as a password provider. Website-only
logins can match [BillBoss](https://billboss.coal.marketing/.well-known/assetlinks.json)
(`com.billboss.app` and `billboss.coal.marketing`) and
[Discord](https://discord.com/.well-known/assetlinks.json) (`com.discord` and
`discord.com`). No edits to those saved entries are needed for Domain or Host
matching. The hostname must be exact and a bare hostname implies HTTPS. Stricter
website rules, blocks and the app's requested account restrictions are respected.

The existing Digital Asset Links client checks the public website, package name,
current SHA-256 signing certificate fingerprint and `delegate_permission/common.get_login_creds`
with Google's service. This can reveal the app being checked. No saved URLs, usernames
or passwords are sent to the verifier. A failed or offline lookup prevents linked fill.
The linked form path omits custom fields and save prompts. The app's other origin and
passkey checks remain in place.

After applying the Android patches see `vault/AUTOFILL.md` for focused tests. On a
test device check mixed prompts, two-step login, single and multiple accounts, a
rejected signer, a blocked host, relocking, cancellation and a game with exposed fields.

## macOS

The optional provider and relay are in `apps/desktop/macos/taviri-passwords` after
applying the clients series. Follow its README to stage the binaries and prepare
signing inputs. The local desktop build script alone cannot provision the
[Apple credential provider entitlement](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.authentication-services.autofill-credential-provider).
The host and extension need matching team identities, valid profiles and their private
app group. The relay verifies its parent and both peers check code identity.

Enable Taviri in macOS Passwords and AutoFill settings. Choose a login and press
**Fill**. The account picker gets labels and short-lived single-use selectors only.
The desktop app checks the account, host, block list, lock and item confirmation before
returning the selection through the system. **Cancel** ends the request. A signed test
build still needs checks for provider discovery, cross-process delivery and actual
target field support. A BillBoss login can match its verified website service. There
is no name-based native BillBoss mapping.

Use synthetic accounts and a test vault for all acceptance checks. Do not submit a
login, post account details or attach screenshots.

## Local assistant handoff

The [optional skill](../skills/taviri-autofill/SKILL.md) works with Codex, Grok,
Claude Code and Antigravity. Install the same `taviri-autofill` directory in the
local skills folder for each assistant that should use it. It has no scheduled work
or network client. It cannot fetch a password, issue an account query or submit a form.

Run `/usr/bin/python3 -I skills/taviri-autofill/scripts/handoff.py check` to validate
a local Mac installation. An explicit `request` can start the verified desktop app
in the background. The person using the computer must invoke the system picker and
choose a login. The result only indicates a local handoff. Nothing reports the selected
account or whether a sign-in succeeded.

Run `python3 -I -B skills/tests/test_handoff.py` for fixture tests of the launcher.
