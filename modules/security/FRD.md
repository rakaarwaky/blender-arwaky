# FRD — Security Policy Feature

## Feature Overview
The Security module is the central owner for file access, archive safety, untrusted code validation, secret redaction, and security audit policies. Other features delegate security-sensitive decisions here to ensure consistent enforcement and prevent unsafe filesystem access or code injection.

## Functional Requirements

### FR-Security-001: File Path Validation

#### Business Logic
File path validation ensures that file access requests respect allowed directories and do not permit path traversal attacks. The validator checks that requested paths either fall within permitted directory trees or are explicitly denied based on security policy.

#### Edge Cases
- Empty paths and whitespace-only inputs are rejected
- URL-encoded traversal sequences (e.g., `%2e%2e%2f`) are decoded and rejected
- Nested `../` sequences at any depth are detected and blocked
- Paths that resolve to files outside allowed directories are denied
- Symbolic link resolution is checked when a resolver is available
- Overly long paths are handled without crashing

#### Technical Specification
| Aspect | Detail |
| --- | --- |
| Input | `SecurityPolicyVO` with `allowed_directories` and optional `path_resolver` |
| Output | `SecurityPolicyVO` with validation result and audit metadata |
| Protocol | `IValidatePathProtocol` |
| Method | `validate_path(request: PathValidationVO) → PathValidationVO` |
| Event | `SecurityAuditEventVO` emitted on denial or allowance |
| Error | Specific error codes for traversal, access denial, and resolution failure |

#### Test
Unit tests verify that allowed paths pass, denied paths are rejected, and edge cases like encoded traversal and symlinks are handled correctly.

#### Metric
Validation success rate, false positive/negative counts, and audit event emission frequency.

---

### FR-Security-002: Archive Validation

#### Business Logic
Archive validation ensures that archive extraction operations respect allowed directories and do not permit path traversal within extracted files. The guard checks extracted file paths against the security policy before allowing access.

#### Edge Cases
- Empty archive entries are rejected
- Entries with `../` in their paths are blocked
- Deep nesting of traversal sequences is detected
- Entries that would extract outside allowed directories are denied
- Symbolic link creation within archives is checked when a resolver is available
- Overly deep nesting levels are blocked

#### Technical Specification
| Aspect | Detail |
| --- | --- |
| Input | `SecurityPolicyVO` with `allowed_directories` and optional `path_resolver` |
| Output | `SecurityPolicyVO` with validation result and audit metadata |
| Protocol | `IExtractArchiveProtocol` |
| Method | `validate_extraction(request: SecurityArchiveExtractionVO) → SecurityArchiveExtractionVO` |
| Event | `SecurityAuditEventVO` emitted on denial or allowance |
| Error | Specific error codes for traversal, access denial, and resolution failure |

#### Test
Unit tests verify that allowed archive extractions pass, denied extractions are rejected, and edge cases like path traversal and deep nesting are handled correctly.

#### Metric
Extraction success rate, false positive/negative counts, and audit event emission frequency.

---

### FR-Security-003: Code Validation

#### Business Logic
Code validation ensures that untrusted Python code does not import forbidden modules or execute dangerous functions. The validator inspects code AST for unsafe patterns and blocks imports of modules like `os`, `subprocess`, `sys`, and `pickle`.

#### Edge Cases
- Empty code payloads are rejected as invalid
- Whitespace-only code is rejected as empty
- Comment-only code is valid (not empty, not blocked)
- Obfuscated code with blocked constructs is still detected
- Dynamically constructed forbidden constructs are blocked
- Allowed builtin operations (math, class definitions) are permitted

#### Technical Specification
| Aspect | Detail |
| --- | --- |
| Input | Raw code string to validate |
| Output | Validation result with violations and audit metadata |
| Protocol | `IValidateCodeProtocol` |
| Method | `validate_code(request: CodeValidationRequest) → CodeValidationResult` |
| Event | `SecurityAuditEventVO` emitted on violation or allowance |
| Error | Specific error codes for blocked imports, function calls, and AST patterns |

#### Test
Unit tests verify that blocked imports (`os`, `subprocess`, `sys`, `pickle`) are rejected, allowed code passes, and edge cases like comment-only code and obfuscated patterns are handled correctly.

#### Metric
Validation success rate, blocked import/function counts, and audit event emission frequency.

---

### FR-Security-004: Redact Sensitive Values

#### Business Logic
Sensitive value redaction detects and redacts credentials, tokens, API keys, and other sensitive values from text and structured data. Patterns match common secrets (passwords, API keys, tokens) and configurable key names. Redaction preserves the structure of the output while replacing values with `[REDACTED]`.

#### Edge Cases
- Quoted key names are matched case-insensitively
- JSON, YAML, and shell `key=value` forms are redacted
- Nested structures with secrets are redacted
- Encoded secrets (base64-like patterns) are redacted
- Spaced secrets in JSON are fully consumed
- Binary data is handled safely without crashing
- Empty text is handled without error

#### Technical Specification
| Aspect | Detail |
| --- | --- |
| Input | `RedactionVO` with text, optional patterns, and key names |
| Output | `RedactionVO` with redacted text and count |
| Protocol | `IRedactSensitiveProtocol` |
| Method | `redact(request: RedactionVO) → RedactionVO` |
| Event | None (redaction is a data transformation, not an audit event) |
| Error | `[REDACTION_FAILED]` on unrecoverable pattern errors |

#### Test
Comprehensive tests verify password, API key, token, and access key patterns are redacted; JSON, YAML, and shell forms are handled; nested structures and encoded secrets are redacted; and edge cases like binary data and empty input are handled gracefully.

#### Metric
Redaction count per invocation, pattern match rate, and false positive/negative rates.

---

### FR-Security-005: Emit Security Audit Events

#### Business Logic
Security audit events emit structured events for diagnostics, monitoring, and compliance. Events capture violations, policy overrides, and other security-relevant occurrences with timestamps, categories, and operation types. Events are emitted by the orchestrator and other capabilities when security decisions are made.

#### Edge Cases
- Events with missing categories default to a safe default
- Timestamps are within reasonable range of current time
- Each emitted event has a unique ID
- Event field preservation (category, operation type) is maintained
- Policy override events include redacted reasons when applicable
- No audit event is emitted when code is allowed without override rule

#### Technical Specification
| Aspect | Detail |
| --- | --- |
| Input | Security policy state, violation/category, operation context |
| Output | Emitted `SecurityAuditEventVO` on the event bus |
| Protocol | `IEmitAuditProtocol` |
| Method | `emit_audit(event_category: ViolationCategory, operation_type: str, ...)` |
| Event | `SecurityAuditEventVO` published to diagnostics |
| Error | Fallback records stored when sink delivery fails |

#### Test
Unit tests verify event ID and timestamp generation, unique IDs per event, timestamp reasonableness, field preservation, and correct emission on policy overrides and violations.

#### Metric
Event emission rate, unique ID collision rate, and field completeness per event.

---

## Public Interface

The module exposes its bounded operations through the contract protocols declared in the shared module. Implementations live in the feature capability files and are wired by the root container.

## Reference

- [PRD.md](../../PRD.md)
- Depends On: `config`, `shared`, `diagnostics`
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [BACKLOG.md](BACKLOG.md)
- [ROADMAP.md](../../ROADMAP.md)