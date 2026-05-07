# Changelog

## [0.0.1] - 2026-05-07

### Bug Fixes

- **Fixed `NameError` crash in `fetch_user_permissions`**
  If `conn.cursor()` raised an exception before the cursor was assigned, the `finally` block would throw a secondary `NameError` on `cursor.close()`, masking the original error. Fixed by initializing `cursor = None` before the `try` block and guarding the close call with `if cursor`.

- **Fixed race condition in `export_to_csv` directory creation**
  The previous `os.path.exists()` + `os.makedirs()` pattern had a TOCTOU (time-of-check-time-of-use) race — if another process created the directory between the two calls, the script would crash with `FileExistsError`. Replaced with `os.makedirs(output_dir, exist_ok=True)`.

- **Fixed script silently exiting with code `0` on failure**
  Unhandled exceptions were logged but the script still returned exit code `0`, making failures invisible to schedulers, CI pipelines, and automation tools. Added `sys.exit(1)` in the top-level exception handler.

- **Removed redundant SQL column alias**
  `GRANTED_BY AS GRANTED_BY` in the query aliased a column to its own name. Simplified to `GRANTED_BY`.

### New Features

- **Optional `SNOWFLAKE_ROLE` support**
  The `SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_USERS` view requires `ACCOUNTADMIN` or a role with `IMPORTED PRIVILEGES` on the Snowflake database. Previously the script relied on the user's default role, which commonly caused silent `Insufficient privileges` errors. A new optional `SNOWFLAKE_ROLE` environment variable can now be set to specify the role explicitly. If omitted, behavior is unchanged (default role is used).

- **`export_to_csv` now returns the output filepath**
  The function previously only logged the path internally. It now returns the filepath so the caller can log or act on the exact file location.

### Configuration

- Updated `.env.example` to document the new optional `SNOWFLAKE_ROLE` variable with a usage note explaining when it is required.
