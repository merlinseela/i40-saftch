# State 3: `Download`

## 1. Purpose

`Download` fetches the compressed job artifact package associated with `context.current_job_id` from the SSOT Proxy and persists it into the ephemeral workspace for extraction.

---

## 2. Entry Preconditions

- `InitializeEnvironment` returned `SUCCESS`.
- `context.current_job_id` is populated.
- The ephemeral workspace exists and `context.logger` is operational.

---

## 3. Responsibilities

1. Record download initiation in both **Host / Process Output** and the **Structured Per-Job Log** (`INFO`), referencing `context.current_job_id`.
2. Invoke `context.api_client.download_job_archive(context.current_job_id, context.workspace.get_download_archive_path())`.
3. Stream the incoming payload to designated `download_archive_path` using `REST_REQUEST_TIMEOUT` enforcement.
4. On success, emit completion to host output and return `SUCCESS`.
5. On any failure (network drop, timeout, HTTP error, or write error), record complete error details and diagnostic trace into the **Structured Per-Job Log** (`ERROR`), emit a notice to host output, and return `FAIL`.

---

## 4. Observability

- **Host / Process Output:** Emits entry notice, completion confirmation, or failure summary pointing operators to the structured job log.
- **Structured Per-Job Log:** MUST log download start (`INFO`) and, upon failure, MUST log the error message and full diagnostic trace (`ERROR`) so the failure reason is preserved for upload to the SSOT.

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | The job artifact archive is completely written at `context.workspace.get_download_archive_path()`. |
| `FAIL` | Diagnostic failure entries are recorded in the Structured Job Log; the FSM bypasses `Unpack` and `TestExecution` and routes directly to `Pack`. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    DL["Download"]
    Unpack["Unpack"]
    Pack["Pack"]

    DL -->|"SUCCESS"| Unpack
    DL -->|"FAIL"| Pack
```

| Returned Status | Next State |
| :--- | :--- |
| `SUCCESS` | [Unpack](/docs/hil_daemon/state_specifications/unpack.md) |
| `FAIL` | [Pack](/docs/hil_daemon/state_specifications/pack.md) |