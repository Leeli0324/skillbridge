---
name: sql-query-reviewer
description: Review SQL queries, migrations and ORM query code for correctness, performance and injection risk. Use when the user asks to review, optimize, explain or write SQL, when a PR touches migrations, or when a query is slow.
license: MIT
version: 1.0.0
tags: [database, sql, review, performance]
globs: ["**/*.sql", "**/migrations/**", "**/*.prisma"]
always: false
allowed-tools: []
when-to-use: "On PRs touching .sql, migrations, or ORM query code"
---

# SQL Query Reviewer

## Purpose

Catch the four classes of SQL defects before review: incorrect results,
poor performance, injection risks, and unsafe migrations.

## When to use

- The user asks to review, optimize, explain, or write SQL.
- A diff touches `*.sql`, migration files, Prisma/ORM query code.
- A query is reported slow in production.

## Instructions

1. Read the query AND the schema it runs against. NEVER guess column
   names or types; if the schema is unavailable, say so explicitly.
2. Check correctness first: join conditions, NULL semantics, GROUP BY
   completeness, implicit type casts.
3. Check performance second: missing indexes, SELECT *, N+1 patterns,
   functions in WHERE clauses that defeat index usage.
4. Check safety: string concatenation into SQL (flag as injection),
   migrations that lock tables or drop columns without backfill.
5. Report in this order: Severity / Line / Problem / Suggested fix with
   concrete SQL.

## Output

A numbered review with severity tags [BLOCKER], [WARN], [NIT], each
including the suggested corrected SQL.
