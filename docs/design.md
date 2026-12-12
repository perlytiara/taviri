# Taviri interface and artwork

[![Taviri](../brand/icon-96.png)](../brand/)

The crossbar of the T is the bow of a key. The slot stays open at toolbar size. The teeth
face right in every locale. Taviri uses its own artwork and takes layout cues from
[Bitwarden’s 2026 design update](https://bitwarden.com/blog/2026-design-update/),
particularly the prominence of search and the grouping of vault navigation.

| Role | Colour | Use |
| --- | --- | --- |
| Mint | `#2BCFB1` | Launcher tile, selected edge and app mark |
| Ink | `#032A23` | Key silhouette and light-theme wordmark |
| Green | `#006957` | Light-theme links, buttons and focus |
| Light mint | `#64E1C4` | Dark-theme links and focus on desktop, web and extension |

Keep the red item icon set distinct from the mint app mark. The gray toolbar state and
the lock badge retain their meanings. Continue to show text labels and visible focus cues.

## Where the interface changes

| Surface | Change | Source |
| --- | --- | --- |
| macOS | Tools and management are grouped. Folders precede archive and trash. The header shows the result count. | [Client patch 12](../clients/patches/0012-Taviri-key-and-vault-navigation.patch) |
| Chrome and Firefox | The branded vault heading, search, active filters and bottom tabs share desktop colours and shapes. | [Client patch 12](../clients/patches/0012-Taviri-key-and-vault-navigation.patch) |
| Web | Search spans the results and filter panel on wide screens. The native layout remains below 1000 pixels. | [Server styles](../server/stack/image/brand.scss) |
| Android | A labelled search target opens the existing search screen. The bottom bar and rail identify the current destination with a tinted background and stronger text. | [Android patch 5](../android/patches/0005-Taviri-key-and-vault-navigation.patch) and [UI tests](../android/patches/0006-Verify-search-accessibility-and-branded-dialogs.patch) |

The desktop and extension use the same SVG module and styles under `libs/taviri`.
The web vault loads its styles through the server template. The original component
handlers still own search, filters, vault selection and account actions. These changes
keep the pinned upstream builds, their feature flags and their attribution.

## Reproduce the checks

Apply both patch series in a clean checkout using [the client instructions](../clients/)
and [the Android instructions](../android/). From this repository's root, run

```sh
python3 tools/check-artwork.py
```

The check compares the [kit](../brand/) to the server paths, client SVGs, toolbar PNG
states and generated Android vectors. It also checks three foreground/background pairs.
It reads source files only. Use `--clients` and `--android` for alternative checkout roots.

After building both extensions, run `node clients/extension/test/brand-check.mjs`.
For Android, run the focused Compose tests from `android/upstream` with the SDK
dependencies available.

```sh
./gradlew :app:testFdroidDebugUnitTest \
  --tests 'com.x8bit.bitwarden.ui.vault.feature.vault.VaultScreenTest' \
  --tests 'com.x8bit.bitwarden.ui.platform.feature.vaultunlockednavbar.VaultUnlockedNavBarScreenTest'
```

Use a disposable local server and fictional items for visual testing. Search for one
favorite and verify that an unrelated item disappears. Clear search, open Favorites,
then return to all items. Check both themes, tab focus, the collapsed sidebar and
large text on a small screen. On Android check the round and themed launchers and
the navigation rail. On macOS check both menu bar appearances. Test a signed build
on a device before distribution. A renderer capture alone cannot verify the system surfaces.
