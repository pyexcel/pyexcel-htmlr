# Memory: pyexcel-htmlr

Read alongside [AGENT.md](AGENT.md), including its existing changelog and version-bump rules. Some existing notes reference `pyexcel-io.yml` and `pyexcel/` paths rather than this repository's `pyexcel-htmlr.yml` and `pyexcel_htmlr/`; verify the actual target before acting while preserving those instructions.

## Purpose and registration
- `pyexcel_htmlr` is a read-only pyexcel-io plugin that extracts HTML tables as sheets. It does not register a writer; pyexcel HTML output requires a separate renderer such as `pyexcel-text`.
- `pyexcel_htmlr/__init__.py` uses `IOPluginInfoChainV2` to register text readers for `html` and `htm`, with separate content (`HtmlPageInContent`), memory (`HtmlPageInStream`), and file (`HtmlPageInFile`) locations. Its standalone `get_data()` delegates to `pyexcel_io.io.get_data` and defaults streams without a file type to `html`.

## Implementation and behavior
- `htmlr.py` parses the entire input using html5lib with its lxml tree builder. `HtmlPageInContent.parse_html()` finds tables using XPath and names them `Table 1`, `Table 2`, etc. The stream reader seeks to the start and reads the stream; the file reader reads a file and closes its handle in `close()`. Pagination through pyexcel-io should not be assumed to make parsing constant-memory.
- `HtmlTable` implements pyexcel-io's `ISheet`. It iterates rows belonging to the current nearest ancestor table, extracts only direct `td` and `th` children of each row (nested table text stays in the containing cell and the nested table remains a separate sheet), and uses empty strings to account for `rowspan` and `colspan`. Check nested tables and span combinations when changing extraction.
- `text_from_element()` collects text and tails, handles `br` and `p` as line breaks, and suppresses text on spans whose inline style contains `display:none`. Numeric and date conversion uses `pyexcel_io.service` and the `auto_detect_int`, `auto_detect_float`, and `auto_detect_datetime` options. The float-infinity path references `self.__ignore_infinity`, which is not initialized in this class; investigate before relying on or changing that behavior.
- Formatting, colors, and charts are outside the README's stated support. The project reads tables rather than preserving arbitrary HTML presentation.

## Dependencies and tests
- Runtime dependencies are `html5lib`, `lxml`, and `pyexcel-io>=0.6.2`; project metadata declares Python >=3.6. Test dependencies include pytest, pyexcel, and pyexcel-text.
- `tests/test_htmlr.py` covers pyexcel integration and fixtures for table naming, hidden text, complex markup, and row/column spans; inputs are in `tests/fixtures/`. Test direct content, memory, and file routes when changing reader dispatch or resource handling.
- From the repository root, `test.sh` runs pytest with doctest modules under coverage. `Makefile` runs lint before tests; `lint.sh` and `format.sh` provide additional tooling. Documentation examples can create files in the working directory.

## Generation and maintenance
- `.moban.yml` imports shared pyexcel-mobans configuration and uses `pyexcel-htmlr.yml`. Explicit targets include `setup.py`, `requirements.txt`, `MANIFEST.in`, `tests/requirements.txt`, `.gitignore`, documentation configuration/index, and `pyexcel_htmlr/_version.py`. Check the configuration, local `.moban.d/` templates, and inherited targets before editing generated outputs. Existing version-bump exclusions in [AGENT.md](AGENT.md) still apply.