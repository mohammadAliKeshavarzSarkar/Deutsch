# S14 — Encrypted local learner-memory prototype

Date: 2026-12-13. Tested revision: `4129281822c527f918aaf542f78d3c1ded188357`.

## Implemented

- `knowledge/retention/snapshot.schema.json`: strict version-1 snapshot schema for complete-state attestation, opaque identifiers, reviewed error metadata, retention records, formative attempts and skill/module evidence. Unknown properties are rejected; raw submissions, passwords and answer keys are not allowed.
- `scripts/learner_memory.py`: optional encrypted local-file adapter using Fernet authenticated encryption. The caller supplies the key; it is never generated automatically, stored beside ciphertext, logged or committed.
- Storage paths inside the repository and symlink paths are rejected. POSIX parent directories must be owner-only (mode 700), and encrypted files are owner-only (mode 600). On Windows, the user must ensure a restrictive user-only ACL.
- Atomic writes and optimistic revision checks prevent accidental stale sequential updates. The API supports authenticated load, encrypted backup, restore with the same key and logical deletion.
- `requirements.txt` pins `jsonschema==4.23.0` and `cryptography==51.0.1`; CI installs the same core dependencies on both platforms.
- `.gitignore` excludes encrypted memory files and backups in addition to the existing private-data directories.

## Automated verification

[Deutsch regression run 49151381546](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49151381546), tested the revision above:

| Runner | Result | Validator |
| --- | ---: | --- |
| Ubuntu | 150/150 tests passed | passed |
| Windows | 150/150 tests passed | passed |

Both validators reported 86 references, 18 grammar modules, 15 vocabulary modules, 3 schemas, 42 vocabulary packages, 45 retrieval chunks and 12 concept cards.

The new tests use synthetic records only. They cover encrypted round-trip, revision conflicts, unknown/raw-submission rejection, wrong-key and tamper failure, ciphertext-only backup/restore, logical deletion, repository-path rejection, broken symlink rejection, file permissions, strict schema validation and explicit Brain snapshot handoff.

## Privacy and security boundaries

- No learner records, keys or private data were written to Git.
- The snapshot's `complete=true` field is a caller attestation, not automatic proof that all sources were captured. Missing, incomplete and complete-empty snapshots remain distinct.
- Fernet encrypts and authenticates snapshot content. Its token creation timestamp remains visible. Key storage is outside this adapter: keep the key in an OS credential vault or password manager, separate from the encrypted file. If the key is lost, the data cannot be recovered.
- The adapter is single-writer local storage. It does not provide multi-process locking, cloud sync, key rotation, credential-vault integration, recovery, consent UI or automatic Brain/tutor UI integration.
- Delete unlinks the live encrypted file; it does not erase backups or guarantee physical erasure from SSDs, filesystem snapshots or other copies. Cryptographic erasure requires destroying all copies of the key, subject to backups and external copies.
- Windows ACLs are not configured by this Python adapter. The caller must protect the containing directory and key.
- The schema limits fields but cannot guarantee that user-entered short evidence notes contain no sensitive content. Keep notes minimal and anonymized.

## Decision and next work

S14 has a tested storage prototype, not a production-ready private memory service. Before real learner data is used, complete a threat model and review, provide explicit consent and lifecycle controls, integrate a supported OS key vault, define recovery/key rotation and backup policy, address concurrent writers, verify Windows ACL behavior, and run a real learner pilot. Keep private data outside Git throughout.
