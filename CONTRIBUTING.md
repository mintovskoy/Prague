# Contributing to Prague

English and Russian are both welcome. Можно писать по-русски.

**For a bug**, use Issues and describe what you expected, what happened and the smallest set of steps that reproduces it. Include the source revision, operating system, display scaling, interface language and whether it happens in a fresh test profile. Remove personal tabs, notifications and account details from screenshots. Never attach a browser profile, cookies, credentials or a full diagnostic dump. For a sensitive issue, see [Security](SECURITY.md).

**For a change**, keep one behavior per pull request. Edit the overlay, not the extracted engine or compiled archives. Keep upstream notices. Use [the Windows build guide](docs/BUILD.md) and run the relevant checks.

- **Native UI:** check Russian and English, both tab orientations, narrow width, keyboard focus, private windows and restart. Use clean test profiles.
- **Defaults:** describe what connects before and after the change. Do not remove sandboxing, site isolation or certificate checks.
- **Website:** follow [web/README.md](web/README.md). Check mobile sizing, keyboard controls, reduced motion and local assets.
- **Claims:** include the test conditions for performance or privacy statements. Do not present a planned feature as available.

Changes are contributed under [MPL 2.0](LICENSE) unless a file has its own terms. Do not upload build outputs, private signing material, logs or test profiles.
