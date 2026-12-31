# ADR-007 ResearchKit from a pinned commit

Status: accepted

Date: 2026-12-31

## Context

The package uses `bb-research-contracts` and `bb-research-bench`, and its tests use `bb-research-testkit`. None of the required versions is on PyPI.

## Decision

`pyproject.toml` requires exact versions. Until they are published, uv builds all three packages from one commit of ResearchKit, which is written out in `pyproject.toml` and in the lockfile. No relative path and no shared workspace is used.

The case runner uses `prepare`, `predict_case`, `network_blocked` and `random_state_restored`, and the comparison uses `find_run`. They are not exported by `bb_bench` itself, so only `adapters/researchkit.py` imports them.

## Alternatives

The exported function `execute` needs a protocol, a split and a dataset that permits evaluation. The manifest of the fixtures permits development only, so one case cannot be a benchmark run. A copy of the functions would drift away from the benchmark.

## Consequences

A fresh clone always gets the same code. The installation needs access to GitHub, and a plain `pip install` of the wheel fails until the packages are on PyPI. A new commit of ResearchKit is a deliberate change that runs the contract tests. After the release, the source entries are removed.

## Origin

LexReason uses the same approach. The decision for this repository is new. The maintainer accepted it on 31 December 2026.
