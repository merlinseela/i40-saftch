# State 4: `Unpack`

## 1. Purpose

`Unpack` extracts the downloaded job artifact archive into the workspace's Extracted Payload Directory so target artifacts, optional input payloads, and the test executor entrypoint are available for `TestExecution`.

---

## 2. Entry Preconditions

- `Download` returned `SUCCESS`.
- The downloaded archive file exists at `context.workspace.get_download_archive_path()`.
- The ephemeral workspace and `context.logger` are operational.

---

## 3. Responsibilities

1. Emit an entry notice to **Host / Process Output** and record an `INFO` entry in the **Structured Per-Job Log** referencing `context.current_job_id`.
2. Invoke `ArchiveProcessor.unpack(context.workspace.get_download_archive_path(), context.workspace.get_extracted_payload_dir())`.
3. On success, emit completion to host output and return `SUCCESS`.
4. On any extraction error (corrupt archive, unsupported compression, invalid archive paths, I/O error), record full error details and diagnostic trace into the **Structured Per-Job Log** (`ERROR`), emit a notice to host output, and return `FAIL`.

---

## 4. Observability & Side Effects

- **Host / Process Output:** Emits unpack start, success confirmation, or failure summary.
- **Structured Per-Job Log:** MUST log unpack initiation (`INFO`) and, upon failure, MUST log the error details and full diagnostic trace (`ERROR`).

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | The downloaded job archive has been extracted cleanly into `context.workspace.get_extracted_payload_dir()`. |
| `FAIL` | Extraction failure diagnostics are captured in the Structured Job Log; the FSM skips `TestExecution` and routes to `Pack`. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    Unpack["Unpack"]
    Exec["TestExecution"]
    Pack["Pack"]

    Unpack -->|"SUCCESS"| Exec
    Unpack -->|"FAIL"| Pack
```

| Returned Status | Next State |
| :--- | :--- |
| `SUCCESS` | [TestExecution](/docs/hil_daemon/state_specifications/test_execution.md) |
| `FAIL` | [Pack](/docs/hil_daemon/state_specifications/pack.md) |