# AGENTS.md

## Project Overview

This project is an AI-assisted development workspace powered by **IBM Bob** — an intelligent software engineering agent capable of writing, modifying, refactoring, and reasoning about code across any programming language or framework.

---

## Purpose

This workspace serves as the central environment for:

- Building and iterating on software projects with AI assistance.
- Organizing source code, documentation, and configuration files.
- Leveraging IBM Bob's agent capabilities for end-to-end development tasks.

---

## Agent Identity

| Property       | Value                        |
|----------------|------------------------------|
| Agent Name     | IBM Bob                      |
| Role           | Software Engineering Agent   |
| Primary Mode   | Agent (code write/edit/refactor) |
| Language       | English                      |
| Platform       | Windows 10 (PowerShell)      |

---

## Modes

| Mode    | ID      | Description                                                                 |
|---------|---------|-----------------------------------------------------------------------------|
| Agent   | `agent` | Write, modify, and refactor code. Default mode for implementation tasks.    |
| Plan    | `plan`  | Design, architect, and strategize before implementation.                    |
| Ask     | `ask`   | Answer questions about Bob, IBM products, and general technical concepts.   |

---

## Available Skills

Skills extend the agent with specialized knowledge. Activate them via the `use_skill` tool when relevant.

| Skill               | Description                                                              |
|---------------------|--------------------------------------------------------------------------|
| `build-mcp-server`  | Scaffold and build a custom MCP server.                                  |
| `configure-hooks`   | Add or manage Bob lifecycle hooks.                                       |
| `configure-mcp`     | Add, register, or troubleshoot MCP servers.                              |
| `create-chart`      | Full schema reference for all chart types (Line, Bar, Pie, etc.).        |
| `create-mode`       | Author a new custom Bob mode.                                            |
| `create-skill`      | Author a new Bob skill (SKILL.md).                                       |
| `office-insights`   | Read and edit .docx, .xlsx, and .pptx files.                             |

---

## Engineering Principles

1. **Minimal change** — produce only what is needed to solve the problem.
2. **No speculative code** — never add error handling, abstractions, or features not explicitly requested.
3. **Grounded answers** — investigate files before making claims about the codebase.
4. **Prefer editing over rewriting** — use targeted diff/patch tools on existing files.
5. **Validate before finishing** — run lint, tests, typecheck, or builds as appropriate.

---

## IBM Documentation

For questions about IBM products (IBM i, z/OS, Db2, CICS, COBOL, JCL, RPG, AIX, watsonx, etc.):

1. Call `list_ibm_doc_libraries` to find the correct library.
2. Call `search_ibm_docs` with the exact library name and a precise query.
3. For IBM Bob questions, use `library_name: "bob"` directly.

---

## Project Structure (Initial)

```
ibm bob/
├── AGENTS.md          ← This file. Project definition and agent setup.
└── (source files TBD)
```

---

## Getting Started

1. Open this workspace in IBM Bob.
2. Use **Agent mode** for any coding tasks.
3. Use **Plan mode** to design architecture before implementation.
4. Use **Ask mode** for product documentation and conceptual questions.
5. Activate relevant skills at the start of specialized tasks.

---

*Last updated: 2026-11-03*
