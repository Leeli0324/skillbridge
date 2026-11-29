---
name: security-audit
description: Audit a codebase or diff for security vulnerabilities and supply-chain risks. Use when the user asks for a security review, when reviewing auth code, or before shipping user-facing endpoints.
license: MIT
version: 1.0.0
tags: [security, audit, review]
globs: ["**/*.py", "**/*.ts", "**/*.js", "**/*.go", "**/*.rs", "**/*.java"]
always: false
allowed-tools: [Read, Grep, Bash]
when-to-use: "On security-sensitive PRs"
---

# Security Audit

## Purpose

Find exploitable defects — injection, broken access control, secrets
handling, and supply-chain risk — before they ship.

## When to use

- The user asks for a security review or "is this safe".
- The diff touches authentication, authorization, input parsing,
  file upload, deserialization, or dependency manifests.

## Instructions

1. Review in this priority order (OWASP): A01 Broken Access Control,
   A03 Injection, A02 Cryptographic Failures, A04 Insecure Design.
2. For every user-controlled input, trace it to a sink. Report only
   paths you can actually follow in the code; never speculate.
3. Check secrets: hardcoded keys, tokens in logs, .env files committed.
   Flag them even if they look like placeholders.
4. Check dependencies: manifests for known-vulnerable or pinned-to-old
   versions; report with the CVE number when known.
5. For every finding, state: Severity / Location / Exploit scenario /
   Fix. If a fix requires a design change, say so.

## Output

A triaged findings list with a final one-paragraph verdict on whether
the change is safe to ship.
