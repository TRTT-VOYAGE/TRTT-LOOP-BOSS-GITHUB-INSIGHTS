# TRTT-Spider-GitHub-Insights

**TRTT Voyage — Brotherhood • Vision • Innovation • Truth**  
**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

### Six Operational Hubs

| Hub | Canonical repository | Responsibility |
|---|---|---|
| Governance | [TheRules](https://github.com/TRTT-VOYAGE/TheRules) | Ownership, policy, privacy, security and evidence |
| AI Factory / GitOps | [DR-DK-SOVEREIGN-AI-OS](https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS) | Inventory orchestration, quality gates, tests and PR preparation |
| CRM Product | [TRTT-CLIENTFLOW](https://github.com/TRTT-VOYAGE/TRTT-CLIENTFLOW) | CRM product runtime, workflows and data contracts |
| Publishing | [TRTT-Voyage-Publishing-Website](https://github.com/TRTT-VOYAGE/TRTT-Voyage-Publishing-Website) | Editorial, SEO and publishing handoff |
| Blogger Theme | [TRTTVOYAG-BLOG-THEME-DESIGH-TEST-AND-DAILY-UPDATE-CENTER](https://github.com/TRTT-VOYAGE/TRTTVOYAG-BLOG-THEME-DESIGH-TEST-AND-DAILY-UPDATE-CENTER) | Blogger XML, design system, responsive layout and assets |
| Registry / Discovery | [GitHub-SEO-Spider-Web-](https://github.com/TRTT-VOYAGE/GitHub-SEO-Spider-Web-) | Public repository catalogue, discovery and verified status links |

These links provide portfolio navigation only. They do not prove runtime integration, data flow, deployment or automated connection. This repository retains its own purpose, source history, licence and technical boundaries.

## Public Spider Web Connection

This repository is listed in the [TRTT Voyage public Spider Web directory](https://trtt-voyage.github.io/TRTT-Voyage-Publishing-Website/spider-web.html) as a Spider GitHub insights workspace.

- Relationship: public portfolio discovery and navigation only.
- Technical dependency: false.
- Canonical public registry: [public-spider-web-graph.json](https://github.com/TRTT-VOYAGE/TheRules/blob/main/registry/public-spider-web-graph.json).

The directory link does not assert runtime, API, package, shared-data, deployment or automated workflow integration.

## GitHub Evidence Analyst — Public Snapshot Contract

**Hub role:** GitHub Evidence Analyst (GUP-02)  
**Contract version:** 1.0.0  
**Mode:** Local, deterministic validation of caller-supplied public repository metadata.

This implementation defines a closed evidence envelope for a public GitHub repository snapshot. It validates field shape, repository identity format, observation timestamp, canonical API URL and caller-supplied SHA-256 syntax. It does not fetch GitHub, independently verify the snapshot, maintain a repository allowlist or claim that a source fact is true.

- Contract: [GitHub Evidence Snapshot Contract](docs/GITHUB-EVIDENCE-SNAPSHOT-CONTRACT.md)
- Validator: [evidence/snapshot_contract.py](evidence/snapshot_contract.py)
- JSON Schema: [github-evidence-snapshot.schema.json](schemas/github-evidence-snapshot.schema.json)
- Tests: [test_snapshot_contract.py](tests/test_snapshot_contract.py)

**Evidence boundary:** PASS means only that the supplied envelope conforms to this local structure. It is not proof of freshness, provenance, repository existence, public visibility, allowlist membership, authorization or live integration. The validator performs no network access, credential reads, filesystem writes or GitHub mutations.
