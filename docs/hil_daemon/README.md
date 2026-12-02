# Language Agnostic Architecture Hardware-in-the-Loop Daemon

```mermaid
stateDiagram-v2
    [*] --> PollJobsState

    %% PollJobsState
    PollJobsState --> InitializeEnvironmentState : SUCCESS
    PollJobsState --> PollJobsState : NO_JOB / FAIL

    %% InitializeEnvironmentState
    InitializeEnvironmentState --> DownloadState : SUCCESS
    InitializeEnvironmentState --> [*] : FAIL (Critical Crash)

    %% DownloadState
    DownloadState --> UnpackState : SUCCESS
    DownloadState --> PackState : FAIL

    %% UnpackState
    UnpackState --> TestExecutionState : SUCCESS
    UnpackState --> PackState : FAIL

    %% TestExecutionState
    TestExecutionState --> PackState : SUCCESS / FAIL

    %% PackState (TODO: noch in routing_table ergänzen)
    PackState --> UploadState : SUCCESS
    PackState --> ResetEnvironmentState : FAIL

    %% UploadState
    UploadState --> ResetEnvironmentState : SUCCESS / FAIL
    UploadState --> UploadState : RETRY

    %% ResetEnvironmentState
    ResetEnvironmentState --> PollJobsState : SUCCESS
    ResetEnvironmentState --> [*] : FAIL (Critical Crash)
```