# Known Limitations

## `find_referencing_symbols` Recall

Non-zero results from `find_referencing_symbols` can be trusted, but zero results cannot: its recall is critically low for the patterns below.

| # | Failure Mode | Mechanism | Recall |
| --- | --- | --- | --- |
| 1 | Dynamic imports via `importlib.util` | `spec_from_file_location()` module loading | 0-10% |
| 2 | Runtime `sys.path` + standard import | `sys.path.insert()` then `from X import Y` | ~0% |
| 3 | Attribute chains on runtime objects | `object.attribute.method()` at runtime | ~0% |
| 4 | Mock references | `mock.method.return_value` in tests | ~0% |
| 5 | String references | Function name in strings/configs | ~0% |

When completeness matters (dead code analysis, refactoring and removal decisions), **ALWAYS** cross-validate `find_referencing_symbols` with `Grep(pattern: "function_name")`, and **NEVER** conclude "zero callers" from `find_referencing_symbols` alone; that Grep is exempt from any Serena tool-enforcement hook. `safe_delete_symbol` uses the same reference finding, so cross-validate with Grep before calling it on a symbol dynamic imports might reference.

## `find_implementations` for Python (LSP -32601)

Serena's default Python language server, Pyright, does not advertise the `implementationProvider` LSP capability, so the method returns JSON-RPC error `-32601 (MethodNotFound)`: protocol-correct, not a Serena or deployment defect. The tool works for Java, TypeScript, Go, C#, and Rust; the alternative Python language servers Serena's configuration can select are not covered here, so verify their behavior before relying on it. For Python, use `find_referencing_symbols`, which finds subclass references, or, when the `mcp__code-review-graph__*` tools are available, `query_graph_tool(pattern="inheritors_of", target="ClassName")`.

## `get_diagnostics_for_symbol` Is Opt-In

The tool is optional upstream (it inherits `ToolMarkerOptional`, disabled by default). This deployment's `lsp-only` Serena context opts it in under `included_optional_tools`, and the environment setup installs that context as `~/.serena/contexts/lsp-only.yml`, so no manual step is needed; editing Serena's global, unmanaged `~/.serena/serena_config.yml` is neither required nor recommended for this tool. A "tool not found" error means the installed context predates the opt-in: do not edit the installed copy, which the next setup overwrites, but re-run the environment setup, then restart Claude Code, because Serena reads its context only when its MCP server starts.
