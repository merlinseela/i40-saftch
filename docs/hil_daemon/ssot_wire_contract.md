# SSOT Wire Contract

> [!IMPORTANT]
> **Status: Postponed**
>
> The transport-level SSOT Wire Contract is intentionally postponed and will be finalized only after the underlying SSOT Digital Twins (Asset Administration Shell models and submodels) are fully defined.

---

## Overview of Pending Scope

Once the SSOT Digital Twin definitions are finalized, this document will specify the authoritative HTTP(S) wire contract between the HiLDaemon and the SSOT ACL Proxy, including:

- Authentication & Security Headers
- Endpoint Paths and specifications for:
    - Job Acquisition
    - Job Artifact Download (`Download`)
    - Job Artifact Upload
- Error Response Semantics (Standardized HTTP status handling across transient and permanent failures)