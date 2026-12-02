# Contributing

Thank you for your interest. Bug reports, ideas, documentation fixes and pull
requests are welcome. This page explains how to report an issue, run the tests
and prepare a change.

## Report an issue

Open an issue on GitHub and include:

- Your Home Assistant version and installation type.
- The debug log of the failed update (remove private data).
- The calendar integration you use.

See [troubleshooting](docs/en/troubleshooting.md) for how to turn on debug
logging.

## Set up the development environment

You need Python 3.13 or newer. The unit tests cover the planning logic, which
has no Home Assistant imports, so they run without a Home Assistant
installation.

```powershell
python -m unittest discover -s tests -v
python -m compileall -q custom_components
```

To try a change in Home Assistant, copy the folder
`custom_components/todo_local_calendar_sync` to `/config/custom_components/`,
restart Home Assistant and enable debug logging for the integration.

## Project layout

| Path                                          | Content                        |
|:----------------------------------------------|:-------------------------------|
| `custom_components/todo_local_calendar_sync/` | The integration                |
| `.../logic.py`                                | Pure planning logic, tested    |
| `.../manager.py`                              | Listeners and calendar access  |
| `.../config_flow.py`                          | Setup and options flow         |
| `.../translations/`                           | `en.json` and `de.json`        |
| `tests/`                                      | Unit tests of the logic        |
| `docs/en/`, `docs/de/`                        | Documentation                  |

## Guidelines

- Keep the deletion rule strict. The integration must delete only all-day
  events named exactly `<title> (<number>)` and the events at a due time that
  it stored itself.
- Put decisions into `logic.py` and cover them with tests. Keep `manager.py`
  thin.
- Keep the keys of `en.json` and `de.json` identical.
- Do not use `<`, `>`, `{` or `}` in translation strings. The interface reads
  them as markup and shows a translation error.
- Write every document in English and German and change both languages in the
  same pull request. If you do not speak German, say so in the pull request
  and a maintainer will add the translation.
- Add a line to the `Unreleased` section of the [changelog](CHANGELOG.md).

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/):

```text
<type>[(scope)]: <description>
```

- Use the imperative mood, lowercase, no trailing period.
- Keep the first line at 72 characters or fewer.
- Common types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`.

## Documentation style

- Use American English in English documents.
- One H1 per file, headings in sentence case, lines at 80 characters or fewer
  except for links, tables and code blocks.
- End each page with a `See Also` section and a single newline.

## Pull request checklist

- [ ] The tests pass.
- [ ] The documentation matches the behavior.
- [ ] English and German documents are both updated.
- [ ] The changelog has an entry.

## See Also

- [README](README.md)
- [Changelog](CHANGELOG.md)
- [Design decisions](docs/en/design-decisions.md)
- [Deutsch: Mitwirken](CONTRIBUTING.de.md)
