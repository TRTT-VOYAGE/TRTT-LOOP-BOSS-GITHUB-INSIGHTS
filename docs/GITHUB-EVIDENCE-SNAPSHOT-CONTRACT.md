# GitHub Evidence Snapshot Contract

**Repository:** TRTT-VOYAGE/TRTT-Spider-GitHub-Insights  
**Hub role:** GitHub Evidence Analyst (GUP-02)  
**Contract version:** 1.0.0  
**Status:** Implemented as an offline structural validator; no runtime integration.

## Purpose

Define a closed envelope for recording an observation of public GitHub repository metadata. This gives downstream planning a stable shape without introducing another repository registry or performing network access.

## Input

The envelope contains a stable evidence ID and schema version; repository full name, numeric GitHub repository ID, public visibility, default branch and archived flag; an RFC 3339 observation timestamp in UTC ending in Z; the canonical GitHub REST repository URL; and a caller-supplied lowercase SHA-256 digest for the snapshot bytes.

The timestamp requires the full date-time form with seconds (YYYY-MM-DDTHH:MM:SSZ), optionally followed by fractional seconds. The schema pattern and Python validator enforce the same UTC-only shape; offsets, lowercase separators, a space in place of T, and omitted seconds are rejected.

Unknown and missing fields are rejected. Private visibility, malformed repository identity, invalid timestamps, noncanonical source URLs and malformed digests are rejected.

## Output

The validator returns a PASS or BLOCK decision, contract version, accepted evidence ID only on PASS, and stable reason codes. Caller-supplied values are not echoed in failure output.

## Trust boundary

- The validator does not fetch GitHub or independently verify supplied facts.
- The digest is caller-supplied; this module does not possess the source bytes and cannot verify digest correspondence.
- A syntactically valid repository name does not prove existence, visibility, allowlist membership or authorization.
- The observation timestamp is caller-supplied and does not prove freshness.
- PASS is structural validation only, not a trusted attestation, policy approval, runtime readiness signal or permission to execute.
- The module performs no network calls, credential reads, filesystem writes, subprocess execution or GitHub mutations.

## Ownership boundary

This hub owns evidence-envelope structure and local validation. Discovery Hub remains the owner of the GUP Core Contract, planner, canonical public repository registry and Spider Web graph. This contract does not create a competing registry or claim a live adapter.

## Validation

From the repository root, run:

    python -m compileall -q evidence tests
    python -m unittest discover -s tests -v
    python -m json.tool schemas/github-evidence-snapshot.schema.json

The test suite covers valid input, determinism, unknown/missing fields, non-object input, private visibility, namespace validation, repository ID typing, archived flag typing, branch traversal, strict RFC 3339 UTC timestamp requirements, canonical URL matching, digest syntax and failure-output redaction.
