# State 5: `TestExecution`

## 1. Purpose

`TestExecution` bridges the generic HiLDaemon lifecycle with target-specific hardware validation. It resolves and executes the payload-supplied test entrypoint according to the `HiLTestExecutor` contract while isolating the daemon orchestrator from unhandled test faults.

---

## 2. Entry Preconditions

- `Unpack` returned `SUCCESS`.
- The job's extracted payload, target artifacts, optional additional input payloads, and test entrypoint reside under `context.workspace.get_extracted_payload_dir()`.
- `context.logger` and `context.workspace` are operational.

---

## 3. Responsibilities

1. Emit an execution start notice to **Host / Process Output** referencing `context.current_job_id`.
2. Locate and load the target-defined test entrypoint from `context.workspace.get_extracted_payload_dir()`.
3. Invoke the test entrypoint via the `HiLTestExecutor` contract, injecting `context` (`JobContext`).
4. On clean completion of the executor, emit a completion notice to host output and return `SUCCESS`.
5. On any failure (missing entrypoint, invalid contract signature, runtime error, or unhandled hardware exception), record full error details and diagnostic trace into the **Structured Per-Job Log** (`ERROR`), emit a failure notice to host output, and return `FAIL`.

---

## 4. Observability
- **Host / Process Output:** Emits execution start, clean completion, or failure diagnostics.
- **Structured Per-Job Log:** During execution, the test payload records chronological validation steps (`INFO`, `WARNING`, `ERROR`) via `context.logger`. If the executor fails or throws an unhandled error, `TestExecution` MUST capture the failure and full trace as `ERROR` entries in the Structured Job Log.
- **Hardware Effects:**
  - The test payload interacts directly with the physical hardware target (as specified by target-specific documentation).
  - The test payload MAY write supplementary output artifacts (e.g., measurement reports, data captures, vector logs) into `context.workspace.get_additional_artifacts_dir()`.

> [!NOTE]
> **Target-Specific Mechanics Deferred:**
> How the test entrypoint is packaged, named, loaded, or executed (for example, dynamic runtime loading vs. process invocation) and how target hardware is configured or programmed are intentionally defined in target-specific documentation.

---

## 5. Exit Postconditions

| Returned Status | Guaranteed Postconditions |
| :--- | :--- |
| `SUCCESS` | The test executor completed without unhandled failure; all recorded logs and any written additional output artifacts are ready for `Pack`. |
| `FAIL` | Unhandled execution failure diagnostics have been recorded in the Structured Job Log; any partial artifacts remain available for `Pack`. |

---

## 6. Return Statuses & Transitions

```mermaid
flowchart LR
    Exec["TestExecution"]
    Pack["Pack"]

    Exec -->|"SUCCESS"| Pack
    Exec -->|"FAIL"| Pack
```

| Returned Status | Next State |
| :--- | :--- |
| `SUCCESS` | [Pack](/docs/hil_daemon/state_specifications/pack.md) |
| `FAIL` | [Pack](/docs/hil_daemon/state_specifications/pack.md) |