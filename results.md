# Initial checks

December 9, 2026. The production listener served Qwen3.6 14B VibeForged v2 Q4_K_M at 98,304 context. These checks used the existing listener.

| Harness | Version | Check | Result |
| --- | --- | --- | --- |
| OpenCode | 2.5.0 | Browser entry and local chat | Authenticated page and API returned HTTP 200. Unauthenticated API returned 401. A CLI prompt produced the requested marker. |
| OpenCode | 2.5.0 | Shell repair | Edited the requested file, preserved the test script, and ran two passing checks. The unchanged implementation failed the multiword case. |
| OpenCode | 2.5.0 | Gitea MCP discovery | Direct MCP discovery returned 25 tools. OpenCode accepted the temporary server definition and listed zero servers. OpenCode tool discovery remains unqualified. |
| OpenHands | 1.7 image tag | Existing deployment | Started with existing state, served its HTML, passed health and reached the llama.cpp model catalog from the application container. A conversation and sandbox runtime remain unqualified. |

The official OpenCode image had a shell and lacked Git. The first cross-harness Gitea trial needs a coding image with the fixture's tools, the same stock model for each harness, and fixture accounts.

## December 9 admission follow-up

| Harness | Test | Independently verified outcome |
| --- | --- | --- |
| OpenCode 2.5.0 | Read-only MCP fixture | The fixture server logged the tool call. The agent returned the exact fixture marker. |
| OpenCode 2.5.0 | Read an issue from a disposable Gitea instance | The container log showed a repository search and an issue-read call for the requested issue. The final reply contained its exact title, confirmed separately through the forge API. The CLI's attached output omitted the intermediate tool lines, so the automatic transcript assertion needed the container log. The disposable containers and network were removed. |
| OpenHands 1.7 with agent-server 1.19.1-python | Local inference and same-session terminal follow-up | The sandbox recorded the requested first reply. On the follow-up, the terminal observation contained 323 and the assistant reported 323. The sandbox reached the app's callback address after publishing 3031 on the Docker bridge gateway as well as host loopback. |

These were capability checks on the active VibeForged deployment. The dedicated Gitea test exposed only read operations. Stock Qwen 27B and issue creation, fork publication, independent PR grading and the same-PR follow-up remain to be run as the matched comparison.

The [deployment-order fixture](fixtures/deploy-order) is reserved for that comparison. Its original project test passes. The untouched implementation passes 1/5 independent first-phase checks and the operator reference passes all 10 first-phase and follow-up checks. The actor checkout should contain only the seed.
