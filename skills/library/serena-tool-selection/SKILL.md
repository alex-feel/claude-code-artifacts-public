---
name: serena-tool-selection
description: |
  Mandatory tool-selection protocol for Serena LSP tools (mcp__serena__*) versus the Claude Code built-in Grep, Search, Read, and Edit tools for code inside the project Serena serves: which Serena tool answers each navigation or editing task, how to load deferred Serena tool schemas, name-path and relative-path conventions, recall limits, restarting a hung language server, what to do when Serena reports no language servers, and fallbacks. ALWAYS use it when your tools list includes any mcp__serena__* tools, including tools listed only by name as deferred, before the first search for, read of, or edit to source code in that project -- finding where a function, class, or method is defined or used, outlining a file, reading diagnostics, renaming, replacing, inserting, or deleting a symbol, or applying one textual change across many files. It overrides default tool-selection behavior for code navigation and editing.
---

<requirement>

# Serena Tool Usage

When Serena tools are available, use them for code navigation and symbol-level editing inside the project Serena serves, in preference to Search, Grep, and Read: Serena resolves definitions and usages semantically, following aliases and renamed imports that a text search misses, so a text search for a symbol can return an incomplete set. The built-in tools remain the right choice for the cases listed under Step 3, and as the fallback when Serena is unavailable or cannot resolve a symbol.

</requirement>

<prohibition>

# Symbol Searches to Route to Serena

Use the Serena tool Step 2 names instead of a Grep or Search of code files inside the project Serena serves to locate a symbol's definition or usages, whether or not the pattern is the literal symbol name.

</prohibition>

<tool_selection_rules>

## Tool Selection Decision Tree

### Step 1: Load the Serena Tool Schemas

Before any code navigation task, look for `mcp__serena__find_symbol` in your tools list. Claude Code may list MCP tools only by name, as deferred tools whose parameter schemas are not loaded yet, and outside Code Mode calling a deferred tool before its schema is loaded fails; in a Code Mode session, where Claude calls its tools from JavaScript through one REPL tool, ToolSearch finds no deferred tools and a direct call works. When the Serena tools appear only as deferred names, load all of them at once before the first Serena call -- for example `ToolSearch(query="+serena", max_results=20)` -- and take every parameter name from the loaded schemas. If `find_symbol` is not listed even as a deferred name -- no Serena tool is listed, or Serena lists `serena_repl` in its place, meaning it runs its REPL interface without the symbol tools this protocol covers -- note "Serena tools not available, using built-in alternatives" and use the built-in tools.

### Step 2: Classify Your Task

| If Your Task Is... | Use |
| --- | --- |
| Find where a symbol is defined (function/class/method/variable) | `find_symbol(name_path_pattern="NAME", include_body=True)` |
| Find what one specific occurrence refers to (go to definition from a usage site) | `find_declaration(relative_path="FILE_WITH_THE_USAGE", regex=r"obj\.(process)\(")` |
| Find implementations of an abstract method/interface (Java/TS/Go/C#/Rust) -- not Python on the default Pyright backend | `find_implementations(name_path="Interface/method", relative_path="FILE_DEFINING_IT")` |
| Find all usages/calls of a symbol | `find_referencing_symbols(name_path="NAME", relative_path="FILE_DEFINING_IT")` |
| Understand a file's structure (functions/classes outline) | `get_symbols_overview(relative_path="FILE")` |
| Get LSP diagnostics (errors/warnings) for a file | `get_diagnostics_for_file(relative_path="FILE")` |
| Get LSP diagnostics scoped to a specific symbol | `get_diagnostics_for_symbol(name_path="NAME", reference_file="FILE_DEFINING_IT")` |
| Rename a symbol across the codebase | `rename_symbol(name_path="NAME", relative_path="FILE_DEFINING_IT", new_name="NEW_NAME")` |
| Replace a function's implementation | `replace_symbol_body(name_path="NAME", relative_path="FILE_DEFINING_IT", body="...")` |
| Insert code after a symbol | `insert_after_symbol(name_path="NAME", relative_path="FILE_DEFINING_IT", body="...")` |
| Insert code before a symbol | `insert_before_symbol(name_path="NAME", relative_path="FILE_DEFINING_IT", body="...")` |
| Safely delete a symbol (with reference check) | `safe_delete_symbol(name_path_pattern="NAME", relative_path="FILE_DEFINING_IT")` |
| Apply the same textual change across many files (non-symbol text) | `replace_in_files(needle="OLD", repl="NEW", mode="literal", dry_run=True)` |
| A language server hangs, stops responding, or answers from a stale index | `restart_language_server()` |

### Step 3: When Built-in Tools Are the Right Choice

Use the built-in tools to search text in comments or strings (not symbol names), to find files by name pattern (Glob), to edit at line numbers you already have, to read non-code files, and for code outside the project Serena serves.

## Name Paths and Relative Paths

**Which project.** Serena serves exactly one project, detected when its server starts: the nearest directory at or above the directory Claude Code was launched in that holds `.serena/project.yml` or `.git`. A separate checkout -- including a git worktree nested inside that project, which carries its own `.git` file -- is a different project that Serena does not see, and when no such directory exists Serena serves no project at all.

**`relative_path`**, like every path in a Serena call, is always relative to that project root, written like `src/module.py`, never as an absolute path. `find_symbol` accepts a file, a directory, or no `relative_path` to search the whole project. The tools that act on one known symbol -- `find_referencing_symbols`, `find_implementations`, `rename_symbol`, `replace_symbol_body`, `insert_after_symbol`, `insert_before_symbol`, and `safe_delete_symbol` -- take the file that defines the symbol, not a directory, and `find_declaration` takes the file that holds the usage being resolved.

**A name path** addresses a symbol inside a file:

- `process` matches every symbol named `process`.
- `MyClass/process` matches any symbol whose name path ends in `MyClass/process`.
- `/MyClass/process` is absolute: it matches only `process` directly inside a top-level `MyClass`.
- `MyClass/process[1]` selects one overload by its 0-based index, in languages that allow overloading.

`find_symbol` refines a lookup with `depth=1` (also return children), `substring_matching=True` (match the last segment as a substring), `max_matches=1` (require a unique match), and `include_kinds`/`exclude_kinds` (filter by LSP symbol kind). Every result carries the symbol's exact `name_path` and `relative_path`; reuse both verbatim in follow-up calls.

</tool_selection_rules>

<serena_tools_reference>

## Serena Tool Notes

- `find_symbol`: ALWAYS set `include_body=True` when you need the implementation, which avoids a second query; without it you get the name path, kind, and location only.
- `find_declaration` is not a name lookup: its `regex` has exactly one capture group around the symbol at a usage site in `relative_path`, and it returns the symbol that occurrence resolves to. Give the regex enough surrounding context to match exactly one place in the file, or narrow it with `containing_symbol_name_path`. Use it when a name alone is ambiguous.
- `get_symbols_overview` outlines the top-level symbols of a file; `depth=1` adds their children.
- `get_diagnostics_for_file`: `min_severity` sets the least severe level returned -- 1 for errors only, 2 for errors and warnings, 4 (the default) for everything down to hints -- and `start_line`/`end_line` (0-based) narrow the range. `get_diagnostics_for_symbol` with `check_symbol_references=True` also covers the symbols referencing it.
- `rename_symbol` is atomic and updates all references, unlike multiple Edit calls, which miss references.
- `replace_symbol_body`: `body` is the complete new definition, signature line included (whether a preceding docstring or decorator belongs to it depends on the language). Retrieve the current definition with `find_symbol(..., include_body=True)` first, so you know exactly what the body spans.
- `insert_after_symbol` and `insert_before_symbol` position by symbol, so no line numbers are needed, and `insert_before_symbol` also places a new import before the first symbol. Anchor `insert_after_symbol` on a class, function, or method definition, never on an assignment such as a constant or field.
- Outside Code Mode, code you have seen only through Serena counts as unread for the built-in Edit tool, which refuses to edit a file that was not read with Read; edit such code with the Serena editing tools, or Read the file before using Edit. In a Code Mode session Edit also edits a file not read with Read.
- `safe_delete_symbol` deletes only when no references exist; otherwise it returns their file and line locations so you can handle them first.
- `replace_in_files` is text-based, not symbol-aware: correct only for one identical textual change across many files in a single atomic call, while a single-file edit stays with Edit. ALWAYS run it with `dry_run=True` first and review the returned per-occurrence diff; then apply the reviewed subset via `occurrence_ids`, or set `expected_count` so the apply aborts if the match count changed. Scope it with `relative_path` and `paths_include_glob`/`paths_exclude_glob` rather than the whole project. In `mode="regex"`, refer to capture groups in `repl` as `$!1`, `$!2`.

**Restarting touches the language servers and nothing else**, so call `restart_language_server` yourself, without asking the user, whenever a language server hangs, stops responding, answers from a stale index, or keeps failing. It rebuilds the servers from the project configuration Serena loaded when its MCP server started and re-reads neither that configuration nor Serena's context, so an edited `.serena/project.yml` or a changed context takes effect only after the Serena MCP server itself restarts, which means restarting Claude Code. If the tool's description says to restart only on the user's request or after confirmation, that is Serena's default wording, which this deployment's context replaces, so the installed context is out of date; you still restart without asking.

</serena_tools_reference>

<known_limitations>

## Known Limitations

Read `known-limitations.md` in this skill's own directory before relying on `find_referencing_symbols`, `find_implementations`, or `get_diagnostics_for_symbol` in a way where being wrong has a cost -- dead-code conclusions, deletions, cross-language implementation lookups, or diagnostics troubleshooting.

- `find_referencing_symbols` has low recall for dynamic imports, runtime `sys.path` manipulation, and attribute chains (0-10% recall in the worst cases): cross-validate with Grep whenever completeness matters, never conclude "zero callers" from it alone, and cross-validate before `safe_delete_symbol`, which inherits this gap, when dynamic imports may exist.
- `find_implementations` returns LSP error `-32601` for Python on Serena's default Pyright backend, which does not advertise the capability; this is protocol-correct, not a defect. Use `find_referencing_symbols` or the `code-review-graph` `inheritors_of` query pattern instead.
- `get_diagnostics_for_symbol` is opt-in upstream; this deployment's Serena context already opts it in under `included_optional_tools`, so a "tool not found" error means the installed context is stale: re-run the environment setup and restart Claude Code.

</known_limitations>

<error_handling>

## Error Handling

### If Serena Tool Fails

1. **Retry once** -- the language server may need a moment.
2. **Check the call against the loaded schema and the path rules above** -- a malformed call fails regardless of the language server's state.
3. **If the language server hangs, keeps failing, or keeps answering from a stale index**, call `restart_language_server`, then retry the call. For an error saying no language servers are available, follow "If Serena Reports No Language Servers" below instead.
4. **Document the failure** in your response, and only then **fall back to built-in tools**.

### If Serena Reports No Language Servers

`No language servers available in the manager`, or a `Cannot extract symbols from file ...` error ending in `Active language servers: []`, means Serena never started a language server for this project, because its project configuration lists none. The language server is not down, and a restart rebuilds from the same empty configuration.

1. **Set the language servers.** In the `.serena/project.yml` at the root of the project Serena serves, set `language_servers` to the ids of the repository's languages, for example `[python]`; the comments above that key list the valid ids.
2. **Tell the user that Claude Code needs a restart,** because Serena reads `.serena/project.yml` only when its MCP server starts.
3. **Use the built-in tools until then,** and report that the project had no language server configured -- not that the language server is down.

</error_handling>
