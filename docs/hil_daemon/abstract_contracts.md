# HiLDaemon Abstract Contracts

This document specifies the **language- and hardware-agnostic interface contracts** that every conforming HiLDaemon implementation MUST realize.

> [!IMPORTANT]
> Implementations MAY map these contracts to idioms appropriate for their implementation language (classes, traits, interfaces, structs, modules, or function tables), provided every behavioral requirement and invariant defined below is satisfied.

---

## 1. Contract Overview

The HiLDaemon architecture isolates orchestration logic from filesystem management, logging, archive processing, networking, and target-specific test execution through seven abstract contracts.

```mermaid
classDiagram
    class BaseState {
        <<interface>>
        +execute(context: JobContext) Status
    }

    class JobContext {
        +config: RuntimeConfig
        +workspace: WorkspaceManager
        +logger: LogAggregator
        +transport: SSOTTransportClient
        +current_job_id: String
    }

    class WorkspaceManager {
        <<interface>>
        +initialize() Void
        +cleanup() Void
        +get_root_path() Path
        +get_job_log_path() Path
        +get_download_archive_path() Path
        +get_extracted_payload_dir() Path
        +get_additional_payloads_dir() Path
        +get_additional_artifacts_dir() Path
        +get_result_archive_path() Path
    }

    class LogAggregator {
        <<interface>>
        +info(message: String) Void
        +warning(message: String) Void
        +error(message: String) Void
    }

    class ArchiveProcessor {
        <<interface>>
        +unpack(archive_path: Path, target_dir: Path) Void
        +pack(target_archive_path: Path, source_files: List~Path~) Void
    }

    class SSOTTransportClient {
        <<interface>>
        +get_next_job_id() Optional~String~
        +download_job_archive(job_id: String, destination: Path) Void
        +upload_result_archive(job_id: String, archive_path: Path) Void
    }

    class HiLTestExecutor {
        <<interface>>
        +execute(context: JobContext) Void
    }

    BaseState ..> JobContext : consumes
    JobContext *-- WorkspaceManager
    JobContext *-- LogAggregator
    JobContext *-- SSOTTransportClient
    HiLTestExecutor ..> JobContext : injected
```

---

## 2. State Contract (`BaseState`)

Every lifecycle state in the FSM MUST implement a uniform execution contract:

- **Signature:** `execute(context: JobContext) -> Status`
- **Single Responsibility:** A state MUST execute only its designated lifecycle phase and MUST NOT invoke another state directly.
- **Routing Output:** A state MUST return one of the valid routing statuses (`SUCCESS`, `FAIL`, `NO_JOB`, `RETRY`) defined in [Finite State Machine](/docs/hil_daemon/finite_state_machine.md).
- **Failure Containment:** A state MUST handle expected operational failures according to its state specification and translate them into the designated return status rather than leaking unhandled exceptions across the orchestrator boundary, unless an unrecoverable runtime fault occurs.

---

## 3. Job Context Contract (`JobContext`)

`JobContext` is the ephemeral per-cycle state board shared across all states during a single job lifecycle.

### Required Members

| Member | Type / Role | Mutability |
| :--- | :--- | :--- |
| `config` | Validated runtime configuration parameters | Read-only after creation |
| `workspace` | `WorkspaceManager` instance bound to `WORKSPACE_DIR` | Handle immutable; filesystem state managed via lifecycle methods |
| `logger` | `LogAggregator` instance bound to the workspace job log path | Append-only during job cycle |
| `transport` | `SSOTTransportClient` instance configured with `API_BASE_URL`, `M2M_TOKEN`, and `REST_REQUEST_TIMEOUT` | Immutable configuration |
| `current_job_id` | Opaque string identifier of the active job | Empty/unset on creation; populated exclusively by `PollJobs` on `SUCCESS` |

### Lifecycle Invariants

- A fresh `JobContext` MUST be instantiated upon every entry into `PollJobs` so no identifier, handle, or state can bleed between jobs.
- Components MUST NOT store job-scoped mutable state in global or process-wide singletons outside `JobContext`.

---

## 4. Workspace Contract (`WorkspaceManager`)

The `WorkspaceManager` owns the ephemeral sandbox directory for a single job and serves as the sole path registry for both the daemon and target test payloads.

### Lifecycle Operations

| Operation | Normative Behavior |
| :--- | :--- |
| `initialize()` | MUST remove any pre-existing content at `WORKSPACE_DIR` (if present) and create a clean, empty root directory ready for writing. MUST fail loudly if deletion or directory creation fails. |
| `cleanup()` | MUST recursively delete the workspace root directory and all its contents if present. MUST fail loudly if deletion fails so subsequent jobs cannot inherit stale artifacts. |

### Abstract Path Registry

Implementations MUST expose logical path accessors for the following workspace locations so callers never hardcode relative paths:

| Logical Role | Lifecycle Phase | Description |
| :--- | :--- | :--- |
| **Workspace Root** | `InitializeEnvironment` → `ResetEnvironment` | Top-level sandbox directory configured by `WORKSPACE_DIR`. |
| **Structured Job Log** | `InitializeEnvironment` → `Pack` | Canonical file path where `LogAggregator` writes structured per-job log entries. |
| **Downloaded Job Archive** | `Download` → `Unpack` | Destination file path for the inbound compressed job package fetched from the SSOT Proxy. |
| **Extracted Payload Directory** | `Unpack` → `TestExecution` | Directory containing the extracted contents of the downloaded job archive, including target artifacts and the test entrypoint. |
| **Additional Input Payloads Directory** | `Unpack` → `TestExecution` | Optional subdirectory inside the extracted payload containing domain-specific test inputs (e.g., stimuli, datasets, reference vectors). |
| **Additional Output Artifacts Directory** | `TestExecution` → `Pack` | Dedicated directory into which test payloads MAY write supplementary result files (e.g., structured reports, traces, captures). Accessing this path SHOULD ensure the directory exists. |
| **Packaged Result Archive** | `Pack` → `Upload` | Destination file path for the outbound compressed result archive containing the structured job log and all files produced in the additional output artifacts directory. |

> [!NOTE]
> **Target-Specific Payload Contents Are Out of Scope Here:**
> This contract intentionally does not mandate target-specific filenames inside the Extracted Payload Directory (such as hardware configuration files, firmware images, bitstreams, hardware descriptors, or language-specific test entrypoints). Concrete target implementations MUST define their expected payload layout and any additional path accessors in target-specific documentation.

---

## 5. Dual-Channel Logging Contract

The HiLDaemon MUST separate local operational visibility from structured per-job diagnostic evidence by maintaining two independent output channels:

### Channel A: Host / Process Output
- Emits real-time daemon lifecycle events, polling status, retry notices, and critical fatal errors to the host process output (e.g., standard output / standard error or host service journal).
- MUST remain operational even when the ephemeral workspace does not yet exist (e.g., during `PollJobs`, `InitializeEnvironment` failure, or `ResetEnvironment` failure).

### Channel B: Structured Per-Job Log (`LogAggregator`)
- Captures chronological lifecycle diagnostics and test execution messages into the workspace's Structured Job Log file so they can be packaged and uploaded to the SSOT.
- MUST support three severity levels:
  - `INFO` — Nominal progress, lifecycle milestones, and verification observations.
  - `WARNING` — Non-fatal anomalies or failed test assertions that do not abort execution.
  - `ERROR` — Faults, exceptions, and failure diagnostics.
- **Timestamp Format:** Every entry MUST include a UTC timestamp formatted in ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ`).
- **Entry Format:** Every entry SHOULD follow a consistent, human- and machine-readable line format combining UTC timestamp, severity level, and message, for example:
  ```text
  [2026-12-09T14:05:12Z] - [INFO] - Environment initialization complete for Job: <job_id>
  ```
- **Durability:** Writes MUST be flushed (or opened/appended/closed atomically per write) so log entries recorded immediately prior to a test crash or failure are preserved on disk for `Pack`.

---

## 6. Archive Contract (`ArchiveProcessor`)

The `ArchiveProcessor` abstracts inbound decompression and outbound compression:

| Operation | Normative Requirements |
| :--- | :--- |
| `unpack(archive_path, target_dir)` | MUST extract all entries from `archive_path` into `target_dir`. MUST raise/return an error if the archive is missing, truncated, corrupt, or unreadable. Implementations SHOULD guard against path-traversal entries escaping `target_dir`. |
| `pack(target_archive_path, source_files)` | MUST create a valid compressed archive at `target_archive_path` containing all files listed in `source_files`. MUST fail loudly if any source file is unreadable or if writing the archive fails. |

> [!TIP]
> When packaging files from the Additional Output Artifacts Directory alongside the Structured Job Log, implementations SHOULD handle nested subdirectories cleanly and prevent silent filename collisions inside the archive.

---

## 7. Test Executor Contract (`HiLTestExecutor`)

The `HiLTestExecutor` contract decouples daemon lifecycle management from target-specific hardware validation logic.

### Division of Responsibilities

| Responsibility | Owner |
| :--- | :--- |
| Acquiring jobs, managing workspace, logging infrastructure, archiving, uploading, teardown | **HiLDaemon Core** |
| Loading/programming target hardware, applying test stimuli, validating hardware responses, writing domain artifacts, releasing hardware handles | **Payload-Delivered Test Executor** |

### Normative Rules

1. **Dynamic Payload Invocation:** `TestExecution` MUST resolve and invoke the test entrypoint delivered within the Extracted Payload Directory using the mechanism defined for that target platform (e.g., dynamic module loading, subprocess invocation, or plugin entrypoint).
2. **Context Injection:** The daemon MUST pass the active `JobContext` (or an equivalent read/access projection exposing the Workspace Manager and Structured Job Logger) to the test executor.
3. **No Direct Return Payload:** The executor contract returns no domain data directly to the FSM (`Void`). Instead:
   - Human-readable execution steps and outcomes MUST be recorded via `context.logger`.
   - Supplementary structured or binary outputs (e.g., measurement logs, captured images, vector tables) MUST be written into the workspace's **Additional Output Artifacts Directory**.
4. **Hardware Resource Cleanup:** Test executors SHOULD release acquired hardware resources (such as DMA buffers, device handles, or bus locks) before exiting—including on error paths—to prevent target lockups or cross-job hardware state bleed.
5. **Failure Propagation:** Unhandled errors or non-zero exit conditions from the test executor MUST be caught by `TestExecution`, logged with full diagnostic details into the Structured Job Log, and mapped to `Status.FAIL` (which still proceeds to `Pack` → `Upload`).

---

## 8. SSOT Transport Client Contract (`SSOTTransportClient`)

The `SSOTTransportClient` isolates all outbound network communication with the SSOT Proxy behind three logical operations:

| Operation | Inputs | Output / Effect |
| :--- | :--- | :--- |
| `get_next_job_id()` | None (uses configured endpoint & M2M credential) | Returns an opaque job identifier string if a pending job exists, or empty/null if no job is queued. Raises/returns a transport error on network failure, timeout, or unexpected HTTP status. |
| `download_job_archive(job_id, destination)` | Active `job_id`, destination file path | Streams the job's compressed artifact package to `destination`. Implementations SHOULD stream in bounded chunks rather than buffering entire payloads in memory. |
| `upload_result_archive(job_id, archive_path)` | Active `job_id`, path to packaged result archive | Uploads the result archive for `job_id` to the SSOT Proxy and confirms acceptance. |

### Transport Requirements

- All requests MUST include the configured M2M authentication credential (`M2M_TOKEN`).
- All requests MUST enforce `REST_REQUEST_TIMEOUT` so stalled network connections cannot hang the single-threaded FSM indefinitely.
- Concrete endpoint paths, payload schemas, job ID encoding, and status codes are decoupled from this contract and will be specified in [SSOT Wire Contract](/docs/hil_daemon/ssot_wire_contract.md).