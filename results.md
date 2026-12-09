# Initial checks

December 9, 2026. The production listener served Qwen3.6 14B VibeForged v2 Q4_K_M at 98,304 context. These checks used the existing listener.

| Harness | Version | Check | Result |
| --- | --- | --- | --- |
| OpenCode | 2.5.0 | Browser entry and local chat | Authenticated page and API returned HTTP 200. Unauthenticated API returned 401. A CLI prompt produced the requested marker. |
| OpenCode | 2.5.0 | Shell repair | Edited the requested file, preserved the test script, and ran two passing checks. The unchanged implementation failed the multiword case. |
| OpenCode | 2.5.0 | Gitea MCP discovery | Direct MCP discovery returned 25 tools. OpenCode accepted the temporary server definition and listed zero servers. OpenCode tool discovery remains unqualified. |
| OpenHands | 1.7 image tag | Existing deployment | Started with existing state, served its HTML, passed health and reached the llama.cpp model catalog from the application container. A conversation and sandbox runtime remain unqualified. |

The official OpenCode image had a shell and lacked Git. The first cross-harness Gitea trial needs a coding image with the fixture's tools, the same stock model for each harness, and fixture accounts.
