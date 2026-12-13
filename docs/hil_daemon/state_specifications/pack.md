# State 6: `Pack`

## 1. Purpose

`Pack` consolidates the Structured Per-Job Log and any supplementary output artifacts produced during `TestExecution` into a single compressed result archive ready for upload to the SSOT Proxy.

---

## 2. Entry Preconditions

- Entered after `TestExecution` (`SUCCESS` or `FAIL`), or directly after a job-level `FAIL` in `Download` or `Unpack`.
- The Structured Job Log exists at `context.workspace.get_job_log_path()`.
- Zero or more supplementary artifact files MAY exist inside `context.workspace.get_additional_artifacts_dir()`.

---

## 3. Responsibilities

1. Emit a packaging notice to **Host / Process Output** and record an `INFO` entry in the **Structured Per-Job Log** before collecting files (so this entry is included in the final packaged log).
2. Assemble the list of files to include in the result archive:
   - MUST include `context.workspace.get_job_log_path()`.
   - If `context.workspace.get_additional_artifacts_dir()` exists, MUST recursively collect all regular files within it.
3. Invoke `ArchiveProcessor.pack(context.workspace.get_result_archive_path(), files_to_pack)` to build the compressed result archive.
4. On success, return `SUCCESS`.
5. On any failure (missing job log, read permission error, insufficient RAM/disk space, or archive creation error), emit a loud fatal diagnostic to host output (and attempt to record the error in the job log if still writable) and return `FAIL`.

---

## 4. Observability 

- **Host / Process Output:** Emits packaging start, completion, or loud fatal error diagnostics.
- **Structured Per-Job Log:** Records packaging start (`INFO`) prior to archiving.

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | A complete, readable compressed result archive exists at `context.workspace.get_result_archive_path()`, containing the Structured Job Log and all collected additional output artifacts. |
| `FAIL` | Result packaging could not be completed locally; triggers immediate unrouted **Critical Crash**. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    Pack["Pack"]
    Up["Upload"]
    Crash(("Critical Crash (Halt)"))

    Pack -->|"SUCCESS"| Up
    Pack -->|"FAIL (Unrouted)"| Crash
```

| Returned Status | Next State / Action |
| :--- | :--- |
| `SUCCESS` | [Upload](/docs/hil_daemon/state_specifications/upload.md) |
| `FAIL` | **Critical Crash** (unrouted transition → immediate non-zero process termination) |