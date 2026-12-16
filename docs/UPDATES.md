# How Prague will update

**Current status · source preview.** No release feed, signed installer or automatic application updates are available. The Windows development launcher verifies a fixed local build. It is not an installer or a signature of origin. Do not use this preview for sensitive everyday browsing. The first production build will require a separate installation.

## What can be checked today

From the repository root, using Python 3:

```sh
python -B tools/check_update_policy.py
python -B -m unittest discover -s tests -p test_update_policy.py
```

The offline check reads `config/mozconfig.in` and `config/policies.json`. It requires the application updater and Windows maintenance service to stay disabled, rejects conflicting options and guards against a preview feed URL. It does not execute the configuration, inspect compiled binaries or verify signatures. It does **not** disable browser security services, certificate updates or extension updates.

## Proposed release path

1. **Separate the installations.** Give production its own installer, profile location, application registration, updater identity and stable channel. Keep internal testing on an isolated channel with independent trust. Preserve profile data on failed updates. Do not rewrite a developer launcher's local hash list after downloading files.
2. **Build and sign the application.** Pin the source revision and dependencies, apply current upstream security fixes, and record the exact build ID, platform, architecture and locale. Sign the application for its platform before creating the complete Mozilla Archive (MAR) from the final application files. Sign the MAR separately. No partial updates initially.
3. **Publish authenticated metadata.** An immutable GitHub Release can store versioned artifacts; a tag, a checksum next to a download or the latest-release API is not an update trust root. The proposal adds [TUF](https://theupdateframework.github.io/specification/latest/) verification to Gecko's normal update path. Bootstrap with a pinned public root. Verify threshold signatures, metadata versions, expiry, target length and digest. Bind a signed target descriptor to Prague, channel, platform, architecture, locale, version and build ID. Never turn an arbitrary remote URL into an executable command.
4. **Check and stage.** Only pass authenticated update data to Gecko. Bind the download to the verified target and restrict redirects to expected HTTPS hosts. Reject stale metadata, wrong targets and non-increasing builds. Gecko must independently verify the MAR signature and product information before applying files at restart. Keep the running version if verification fails; restore the previous installation on a failed apply. Use a higher-version signed fix for regressions, not a downgrade.
5. **Protect the keys.** Separate platform, MAR and metadata signing. Keep private keys out of source, logs and ordinary CI. Rotate public roots and MAR certificates with a tested overlap; rehearse revocation. Use read-only, SHA-pinned validation jobs for contributions. Signing and publication require separate approval. No tag or publishing workflow is needed for this preview.

### Fork-specific gates

- In `toolkit/mozapps/update/updater/moz.build` the pinned upstream code maps unknown channels to **development certificates**. Map Prague explicitly to its own primary and backup public certificates. Fail the production build on missing keys or unknown channels; exclude test/DEP updaters. Keep `MOZ_VERIFY_MAR_SIGNATURE` enabled. Never enable unverified updates.
- Set `MAR_CHANNEL_ID` and a matching, non-empty `ACCEPTED_MAR_CHANNEL_IDS` for each distribution. Check the packaged settings and native verifier. An empty list must not silently remove the channel check.
- The checker in `toolkit/mozapps/update/UpdateService.sys.mjs` uses the application URL and possible enterprise overrides. Changing a legacy preference is insufficient. No endpoint, override or retry may bypass signature checks or switch to another vendor's update feed.
- Fetch small static metadata periodically while running, with jitter and backoff. Provide a manual check, clear restart prompt and last successful check. Send no profile IDs, cookies, browsing data or analytics. Disclose that the hosting provider sees the connecting IP address. Test that repeated failures surface a warning without a retry loop.

## Validation before the first public release

| Target | Required evidence |
| --- | --- |
| Windows x64 first | Per-user installation, timestamped Authenticode signatures, publisher checks for the updater, no borrowed maintenance service. Test a standard user account, paths with spaces, restart and uninstall. |
| macOS Apple silicon | Native build and hardware tests. Use Prague bundle/helper identifiers and signing requirements, not upstream team identifiers or generic certificate exceptions. Verify Developer ID, hardened runtime, notarization, stapling and Gatekeeper on a fresh Mac. |
| Linux x64 | Signed archive with independent verification. Test supported distributions on Wayland and X11. Only user-writable standalone installs self-update; package-managed builds must leave updates to the package manager. |

For **every target**, test two private signed builds on an isolated staging feed. Apply N → N+1, compare the result with a clean N+1 installation, verify normal startup and preserve a synthetic profile. Test tampered metadata, expired metadata, a validly signed wrong-channel MAR, an invalid MAR signature, an old build, insufficient disk space and an interrupted update. Verify recovery and key rotation, not only successful downloads.

Keep the public feed closed until all target checks pass. Start with opt-in testers, promote the same reviewed artifacts to stable, and pause the feed on regressions. Maintain a process for upstream security releases and expiring metadata even when there is no feature release.

## Primary references

[Gecko update implementation](https://source.firefox.dev/docs/toolkit/mozapps/update/docs/Implementation.html) · [Signing order](https://source.firefox.dev/docs/taskcluster/signing.html) · [Update verification](https://source.firefox.dev/docs/tools/update-verify/index.html) · [GitHub immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)

[Windows signing](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool) · [Apple notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution/) · [macOS build](https://source.firefox.dev/docs/setup/macos_build.html) · [Linux build](https://source.firefox.dev/docs/setup/linux_build.html)
