# Hardware-in-the-Loop Daemon (HiLDaemon)

> [!NOTE]
> **Specification Baseline:** `v0.1.1` (Language-Agnostic Documentation)
>
> This documentation defines the **language- and hardware-agnostic specification** of the i40-SAFTCH HiLDaemon. It serves as the authoritative architectural baseline that concrete target implementations (in any programming language and on any edge hardware family) must conform to.

---

## Overview

The **HiLDaemon** is the edge-side execution agent of the **i40-SAFTCH** distributed Hardware-in-the-Loop (HiL) testing framework. Deployed directly on (or coupled to) a physical hardware target, its sole responsibility is to continuously acquire pending test jobs from the Single Source of Truth (SSOT) Proxy, execute them inside a clean, isolated environment, and return the resulting logs and test artifacts.

Rather than exposing inbound control ports on lab or shop-floor devices, the HiLDaemon operates on a **stateless, pull-down execution model**:

- **Outbound-Only Communication:** The edge node initiates all requests to the SSOT Proxy, bypassing inbound firewall rules, NAT boundaries, and complex VPN setups.
- **Self-Paced Execution:** A daemon only polls for a new job once the previous test cycle has completed and been torn down, naturally matching workload intake to actual hardware capacity.
- **Zero Persistent Job State:** Every test cycle starts from a fresh execution context and a clean workspace, ensuring deterministic, repeatable hardware validation without cross-job side effects.
- **Strict Failure Transparency:** Guided by i40-SAFTCH's core philosophies (**Left-Shifting**, **Fail Fast and Loudly**, and **Offensive Programming**), the daemon reports job-level failures back to the SSOT while halting immediately and loudly on unrecoverable local environment faults.

---

## Core Features

### 1. Deterministic Finite State Machine (FSM) Orchestration
The entire job lifecycle is driven by a strict, single-threaded Finite State Machine with an explicit transition table. Every phase is isolated into a discrete state that returns a well-defined routing status (`SUCCESS`, `FAIL`, `NO_JOB`, `RETRY`). Undefined transitions are treated as fatal contract violations and terminate the daemon immediately.

### 2. Ephemeral Workspace Isolation & Storage Protection
Each job runs inside a freshly initialized, sandboxed workspace that is wiped prior to artifact download and removed during teardown. Because workspace location is configurable, deployments can target volatile memory (e.g., RAM-backed tmpfs) to eliminate flash/SD-card wear during continuous high-frequency testing, falling back to persistent storage only when artifact sizes require it.

### 3. Decoupled, Payload-Driven Test Execution
The HiLDaemon intentionally separates **job lifecycle management** (networking, archiving, workspace control, logging) from **target-specific test logic**. Target artifacts and the test executable are delivered dynamically as part of each job package and invoked through an abstract execution contract, keeping the daemon core independent of specific hardware families, toolchains, or test suites.

### 4. Dual-Channel Observability & Failure Artifact Preservation
The daemon maintains two distinct logging channels:
- **Process/System Output:** Real-time operational status emitted locally for operators or host service managers.
- **Structured Job Log:** A per-job, UTC-timestamped, severity-leveled log file captured throughout the job lifecycle.

If artifact download, unpacking, or test execution fails, the daemon still routes through result packaging and upload so the failure log and diagnostic context are preserved in the SSOT rather than lost silently on the edge node.

### 5. Resilient Network Handling & Rate Protection
To operate reliably across unstable lab or enterprise networks without triggering rate limiters or overwhelming the SSOT Proxy, the daemon supports configurable:
- Polling intervals when no jobs are queued.
- Inter-job cooldown delays to prevent request storms when short tests finish rapidly.
- Request timeouts and retry backoff intervals for transient network errors and result uploads.

### 6. Authenticated Machine-to-Machine (M2M) Transport
All communication with the SSOT Proxy uses bearer-token M2M authentication over HTTP(S) (HTTPS strongly recommended), ensuring only authorized edge nodes can claim jobs, download test packages, and submit results.

### 7. Loud Critical-Failure Semantics
Where local integrity can no longer be guaranteed—specifically during **Environment Initialization**, **Result Packaging**, or **Environment Reset**—the HiLDaemon refuses to limp forward. Because external health monitoring is outside the `v0.1.1` scope, these faults trigger an intentional, loud process termination to prevent silent data loss or corrupted follow-up runs.

---

## Detailed Documentation

This `README.md` serves as the entry point for the HiLDaemon specification. Detailed architectural, behavioral, and protocol definitions are organized into the following modular documents:

| Document | Description |
| :--- | :--- |
| [**Architecture & FSM**](./architecture_and_fsm.md) | High-level component architecture, the `v0.1.1` language-agnostic Finite State Machine diagram, transition routing rules, and failure vs. critical-crash semantics. |
| [**State-by-State Specifications**](./state_specifications.md) | Detailed behavioral contracts for every lifecycle state, including preconditions, responsibilities, side effects, postconditions, and return status rules. |
| [**Abstract Contracts**](./abstract_contracts.md) | Language- and hardware-agnostic definitions for the **Workspace**, **Logging**, and **Test Execution** interfaces. |
| [**Configuration Parameters**](./configuration.md) | Required runtime configuration keys, semantics, units, operational trade-offs (e.g., RAM vs. persistent storage, polling cadence), and validation expectations. |
| [**SSOT Wire Contract**](./ssot_wire_contract.md) | The transport-level contract between the HiLDaemon and the SSOT Proxy: endpoints, authentication, job ID encoding, archive payloads, and error handling. |

---

## Related Repository Documentation

- [i40-SAFTCH Root Overview](../../README.md) — Framework architecture and core engineering philosophies.
- [Project Roadmap](../roadmap.md) — Release milestones and version scoping.
- [Target-Specific Hardware Docs (Example: ZedBoard)](../zedboard/README.md) — Hardware- and implementation-specific setup outside this language-agnostic specification.