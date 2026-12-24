# Privacy

*Last updated 24 December 2026.*

Tapnaut is an open-source testing tool, plus this website. Neither collects personal data. This
page says exactly what happens to data, so you can check it against the source code.

## This website

- **Hosting:** the site is served by GitHub Pages. GitHub receives your IP address and browser
  details when you load a page, as any web host does, and handles them under the
  [GitHub Privacy Statement](https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement).
- **No cookies, no analytics, no tracking.** The only thing the pages store in your browser is your
  choice of dark or light theme, if you make one (in local storage, never sent anywhere).
- **Nothing from other sites.** Fonts and images are served from this site, so your browser
  doesn't contact anyone else while you read it.
- **No forms.** The site doesn't ask for or collect anything you type.

## The Tapnaut tool

Tapnaut runs on your computer or in your CI. It sends no telemetry, usage statistics or crash
reports to anyone.

- **Scripted tests and the crawler** (`steps:` tests, `tapnaut explore --explorer crawl`) run
  entirely on your machine and your devices. Nothing leaves them.
- **AI features** (plain-language goals, `tapnaut explore` with the AI explorer) send, for each
  step, the current screen's element list and, unless you use `--no-screenshots`, a screenshot to
  Anthropic's Claude API, using **your own API key**. That data is handled under your agreement with
  Anthropic. Passwords and other secrets are never sent: the AI only ever sees placeholders such
  as `{{PASSWORD}}`, and the values are typed by Tapnaut on your device.
- **Reports, screenshots, videos and device logs** are written to your `runs/` folder and stay
  there. Secret values are removed from them.
- **The MCP server** for coding agents runs on your machine and only reads and writes inside your
  project folder.
- **Connections it makes:** to your devices (over adb, or on `localhost` to the iOS simulator's test
  runner), to Anthropic's API for AI features, and once, for `tapnaut ios setup`, to GitHub to
  download WebDriverAgent.
- **Installing:** downloads from PyPI (`pip install tapnaut`) are handled under the
  [PyPI privacy notice](https://policies.python.org/pypi.org/Privacy-Notice/).

## Questions

Open an issue at [github.com/mukeshkharita/tapnaut](https://github.com/mukeshkharita/tapnaut/issues).
If this page changes, the date at the top changes too.
