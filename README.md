<p align="center">
  <img src="docs/media/prague.svg" width="100%" alt="Prague Browser. The Vltava at night.">
</p>

<p align="center">
  <strong>English</strong> &nbsp; · &nbsp; <a href="README.ru.md">Русский</a>
</p>

# Prague Browser

An independent desktop browser built on Gecko. Move tabs to the left, put a focus timer next to search, or hide every widget with one switch.

[Build on Windows](docs/BUILD.md) &nbsp; / &nbsp; [Privacy](docs/PRIVACY.md) &nbsp; / &nbsp; [Update design](docs/UPDATES.md) &nbsp; / &nbsp; [Contribute](CONTRIBUTING.md)

> **Source preview.** There is no signed installer or automatic security update channel. This checkout is for development, not sensitive everyday browsing.

## Make a new tab yours

<img src="docs/media/widgets-en.png" width="100%" alt="Prague's dark new tab, with the clock and calendar next to the seven-widget picker.">

*New tab and widget library, captured in a clean English test profile.*

**Seven local tools.** Start a focus session, check the week or a second time zone, calculate, convert units, track the passing day, or jot down an idea. A note belongs to the current tab and disappears on reload. Turn the entire set off without losing your layout.

**Four edges.** Place tabs at the top or bottom, or go vertical at either side. Bookmark and history controls stay within reach when their panel is closed. At narrow widths, extra tools move into overflow rather than displacing tab search.

**A quieter start.** Choose from twelve original wallpapers and eight solid shades. New profiles use Strict tracking protection, HTTPS-Only and DuckDuckGo. Remote search suggestions, account sign-in and sponsored recommendations are off. [What can still connect?](docs/PRIVACY.md)

## From source to window

This repository carries the Prague changes, not a copy of every unchanged Gecko file. The [input lock](config/sources.json) pins Firefox **162.0.1** and the matching Russian localization. The scripts verify these inputs, then apply the browser changes before compilation.

| Explore | Start here |
| :--- | :--- |
| Identity, icons and native chrome | [Artwork](assets/) · [Interface](ui/) |
| Rail, placement and overflow | [Layout](stage-layout/) · [Rail](stage-rail/) |
| New-tab components and preferences | [Widgets](stage-dock/widgets/Prague.jsx) · [Integration](stage-home/) |
| Defaults and acceptance checks | [Policy](config/policies.json) · [Checks](qa/) |
| Bilingual product site | [React + Vite](web/) |

For a quick local check without a browser build:

```sh
python -B tools/check_update_policy.py
python -B -m unittest discover -s tests
```

## What comes next

Windows x64 is the development target. A current security baseline, clean-machine builds and a signed update path come before distribution. Linux x64 and macOS on Apple silicon are planned, not available. There are no release downloads in this repository.

[Build guide](docs/BUILD.md) · [Release gates](docs/UPDATES.md) · [Report a problem](CONTRIBUTING.md) · [Security](SECURITY.md)

---

[MPL 2.0](LICENSE) · [Notices](NOTICE) · Built on Mozilla's open-source browser work. Prague is independent and is not endorsed by Mozilla.
