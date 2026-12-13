# HiLDaemon Configuration Parameters

This document defines the required runtime configuration keys and operational semantics for the HiLDaemon.

---

## 1. Configuration Loading & Validation Semantics

Runtime configuration MUST be supplied externally (for example, via a `.env` file or host process environment variables) rather than hardcoded into daemon binaries or source code.

In alignment with **Fail Fast and Loudly** and **Offensive Programming**:

- Every required key listed in Section 2 MUST be present and non-empty.
- Numeric timing parameters MUST parse cleanly into strictly positive integers (`> 0`).
- If any required parameter is missing, empty, or malformed, the HiLDaemon MUST abort immediately with a clear diagnostic message naming the offending key rather than silently substituting insecure defaults.


---

## 2. Required Configuration Keys

| Key | Type | Units | Required | Purpose |
| :--- | :--- | :--- | :---: | :--- |
| `API_BASE_URL` | URI String | — | REQUIRED | Base URL of the SSOT Proxy API. |
| `M2M_TOKEN` | Secret String | — | REQUIRED | Machine-to-Machine bearer token authenticating this edge daemon to the SSOT Proxy. |
| `WORKSPACE_DIR` | Filesystem Path | — | REQUIRED | Root directory used for ephemeral per-job workspace sandboxing. |
| `POLL_INTERVAL_SECONDS` | Positive Integer | Seconds | REQUIRED | Delay before polling again when the SSOT Proxy reports no pending jobs (`NO_JOB`). |
| `REST_REQUEST_TIMEOUT` | Positive Integer | Seconds | REQUIRED | Maximum duration allowed for any outbound network request to the SSOT Proxy. |
| `REST_RETRY_TIME` | Positive Integer | Seconds | REQUIRED | Backoff delay before retrying failed polling or result-upload network requests. |

>[!NOTE]
>
> REST timings and M2M_TOKEN are not yet final. Will be revisited.

---

## 3. Parameter Specifications

### `API_BASE_URL`
- **Format:** Absolute HTTP(S) base URL pointing to the deployed SSOT Proxy root route (without a trailing slash, or normalized consistently by the transport client).
- **Normative Requirements:**
  - The daemon MUST direct all outbound SSOT requests relative to `API_BASE_URL`.
  - Deployments SHOULD use `https://` rather than plain `http://` to protect the `M2M_TOKEN`, job packages, and test results in transit.
  - Implementations MUST NOT enforce a hardcoded scheme restriction that blocks local lab testing over `http://` when explicitly configured, though `https://` is STRONGLY RECOMMENDED.

---

### `M2M_TOKEN`
- **Format:** Opaque non-empty secret string supplied as the Machine-to-Machine bearer credential on authenticated SSOT Proxy requests.
- **Normative Requirements:**
  - MUST be attached to every protected outbound request to the SSOT Proxy.
  - MUST NOT be committed to version control, echoed to host stdout/stderr, or written into structured job logs or result archives.

> [!CAUTION]
> Treat `M2M_TOKEN` as a sensitive password. Each edge target SHOULD be provisioned with a unique token where supported by the deployment, rather than sharing a single credential across multiple devices.

---

### `WORKSPACE_DIR`
- **Format:** Absolute filesystem path to the directory managed by `WorkspaceManager`
- **Normative Requirements:**
  - The HiLDaemon MUST have full read, write, create, and recursive delete permissions on `WORKSPACE_DIR`.
  - `WORKSPACE_DIR` MUST be dedicated exclusively to the HiLDaemon; `InitializeEnvironment` and `ResetEnvironment` recursively delete this directory on every job cycle.

---

### `POLL_INTERVAL_SECONDS`
- **Format:** Strictly positive integer representing seconds (template baseline: `30`).
- **Normative Requirements:**
  - When `PollJobs` receives a `NO_JOB` response from the SSOT Proxy, it MUST wait `POLL_INTERVAL_SECONDS` before initiating the next poll cycle.

> [!WARNING]
> Setting `POLL_INTERVAL_SECONDS` to overly aggressive (very low) values can trigger upstream rate limiters, reverse proxies, or Web Application Firewalls (such as Cloudflare) to throttle or block the edge device as automated abuse. Choose a cadence appropriate for both test latency expectations and infrastructure rate limits.

---

### `REST_REQUEST_TIMEOUT`
- **Format:** Strictly positive integer representing seconds (template baseline: `30`).
- **Normative Requirements:**
  - MUST be applied to every outbound request issued by `SSOTTransportClient` (job polling, job archive download, and result archive upload).
  - If a request exceeds `REST_REQUEST_TIMEOUT`, the transport client MUST abort the request and raise a transport error so the active state can apply its defined failure or retry transition instead of deadlocking the FSM.

---

### `REST_RETRY_TIME`
- **Format:** Strictly positive integer representing seconds (template baseline: `120`).
- **Normative Requirements:**
  - When `PollJobs` encounters a network or transport error (`FAIL`), it MUST wait `REST_RETRY_TIME` before re-entering `PollJobs`.
  - When `Upload` encounters an upload error (`RETRY`), it MUST wait `REST_RETRY_TIME` before retrying the upload.
  - `REST_RETRY_TIME` SHOULD be configured conservatively higher than `POLL_INTERVAL_SECONDS` to avoid request storms during SSOT Proxy maintenance or network outages.