# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-02

### Added

- Add a custom integration that shows the open items of a list as one event
- Add a setup flow with one entry per list, installable through the Marketplace
- Add an options flow for the title, the update rules, the time and the delay
- Update the event in place instead of replacing it after every change
- Delete only events named exactly `<title> (<number>)`
- Refuse a title that another list already uses in the same calendar
- Keep the events of past days as a history when deletion is switched off
- Add the `todo_local_calendar_sync.rebuild` action to update all events now
- Write every step to the debug log of the integration
- Add English and German translations and documentation
- Add unit tests for the planning logic
- Add the MIT license

[Unreleased]: https://github.com/BetaHydri/ha-todo-calendar-sync/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/BetaHydri/ha-todo-calendar-sync/releases/tag/v0.1.0
