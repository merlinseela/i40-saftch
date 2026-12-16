# State 7: `Upload`

## 1. Purpose

`Upload` transmits the packaged result archive for `context.current_job_id` to the SSOT Proxy so the test logs and output artifacts are durably recorded in the Single Source of Truth before the local ephemeral workspace is destroyed.

---

## 2. Entry Preconditions

- `Pack` returned `SUCCESS`.
- `context.current_job_id` is populated.
- The packaged result archive exists at `context.workspace.get_result_archive_path()`.
- `context.api_client` is configured with `API_BASE_URL`, `M2M_TOKEN`, and `REST_REQUEST_TIMEOUT`.

---

## 3. Responsibilities

1. Emit an upload attempt notice to **Host / Process Output** referencing `context.current_job_id`.
2. Invoke `context.api_client.upload_result_archive(context.current_job_id, context.workspace.get_result_archive_path())` with `REST_REQUEST_TIMEOUT` enforcement.
3. On confirmed acceptance by the SSOT Proxy, emit upload confirmation to host output and return `SUCCESS`.
4. On any upload failure (network interruption, timeout, or non-success HTTP status), emit diagnostic details and retry countdown to host output, sleep for `REST_RETRY_TIME`, and return `RETRY`.

---

## 4. Observability

- **Host / Process Output:** MUST emit upload initiation, confirmation on success, and clear retry diagnostics (including error details and `REST_RETRY_TIME` wait notice) on failure.
- **Structured Per-Job Log:** Implementations MAY append upload lifecycle messages to the local job log for operator debugging, noting that the already-packed result archive at `context.workspace.get_result_archive_path()` is not repackaged between `Upload` retries.

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | The SSOT Proxy has acknowledged receipt of the result archive for `context.current_job_id`; the workspace is now safe to tear down in `ResetEnvironment`. |
| `RETRY` | The daemon has waited `REST_RETRY_TIME` and retains the intact result archive on disk for the next upload attempt. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    Up["Upload"]
    Reset["ResetEnvironment"]

    Up -->|"SUCCESS"| Reset
    Up -->|"RETRY (wait REST_RETRY_TIME)"| Up
```

| Returned Status | Next State |
| :--- | :--- |
| `SUCCESS` | [ResetEnvironment](/docs/hil_daemon/state_specifications/reset_environment.md) |
| `RETRY` | `Upload` |