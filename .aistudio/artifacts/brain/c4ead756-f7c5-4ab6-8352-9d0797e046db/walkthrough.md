# Security Summary

**Reviewed Files**: 14
**Issues Resolved**: 4

### Issues Resolved
| Area | File | Line | What Was Happening | Impact | Status | How It Was Fixed |
|---|---|---|---|---|---|---|
| URL Host Validation | `maxtoota/core.py`, `src/lib/maxtoota.ts` | 122, 573 | URL parsing matched `/book_content/b/{id}` on any scheme or host instead of restricting to `ablibrary.net`. | Medium | Fixed | Parsed URLs strictly, allowed only `http`/`https` schemes and `ablibrary.net` / `www.ablibrary.net` hosts, and verified positive integer book IDs. |
| Redirect Destination Check | `maxtoota/core.py` | 192 | HTTP client followed redirects without limiting redirect count or checking the final destination host. | Medium | Fixed | Set `max_redirects = 5`, explicitly enforced TLS certificate verification (`verify=True`), and blocked redirects leaving `ablibrary.net`. |
| File Path Confinement | `maxtoota/core.py` | 114 | Output directories and generated filenames were combined without explicit base-directory boundary checks or Windows reserved-name filtering. | Medium | Fixed | Added `_validate_positive_int`, `_resolve_within` base-directory confinement checks, `..` stripping, Windows reserved-name handling, and temporary file cleanup on write errors. |
| State & Settings Validation | `maxtoota/state.py`, `maxtoota/app.py`, `src/App.tsx` | 100, 876, 23 | Loaded state, browser storage entries, and settings accepted unbounded values and arbitrary status/language strings. | Low | Fixed | Restricted `status`, `language`, and `page_size` to explicit allowlists, clamped numeric settings (`delay`, `max_retries`, `max_concurrent`), stripped NUL bytes from paths, and validated directory type before opening. |

### Safeguards Verified
| Area | File | How It's Protected |
|---|---|---|
| Secrets & API Keys | `.env.example`, `maxtoota/*` | Zero hardcoded credentials and no external API keys required. |
| Git Hygiene | `.gitignore`, `maxtoota/.gitignore` | Excludes `.env*`, keystores, certificates, `state.json`, scrape/output folders, logs, build artifacts, caches, and IDE/OS metadata. |
| Safe Rendering & Links | `src/App.tsx`, `src/components/*.tsx` | Uses React safe text rendering without raw HTML injection and sets `rel="noopener noreferrer"` on external links. |
| Dependency Audit | `bun.lock` | `bun audit` checked 261 packages with 0 vulnerabilities found. |

## PoC Verification

### Disallowed URL Host & Scheme Injection

#### Summary
| Field | Value |
|---|---|
| Issue Type | Improper URL Host & Scheme Validation |
| Impact | Medium |
| Affected File | `maxtoota/core.py:122` |
| Test Scenario | `http://127.0.0.1/book_content/b/1`, `http://169.254.169.254/latest/meta-data/book_content/b/1`, `javascript://ablibrary.net/book_content/b/1`, `https://ablibrary.net.evil.example/book_content/b/1` |

#### How It Was Fixed
Added strict `urlparse` checks requiring `http`/`https` scheme, exact hostname membership in `{"ablibrary.net", "www.ablibrary.net"}`, and anchored path matching.

#### Step-by-Step Trace
| Step | What Happens in the Code | Outcome |
|---|---|---|
| 1 | Untrusted URL enters `extract_book_id` | Input trimmed and length-checked |
| 2 | `urlparse` validates scheme and hostname | Non-HTTP(S) schemes and non-allowlisted hosts return `None` |
| 3 | `StateManager.add_book` rejects `None` book ID | **Handled Safely** |

#### Conclusion
**Fix Verified** - Only valid `ablibrary.net` book URLs are accepted.

### Directory Traversal & Reserved Filename Handling

#### Summary
| Field | Value |
|---|---|
| Issue Type | Path Confinement & Unsafe Filename |
| Impact | Medium |
| Affected File | `maxtoota/core.py:114` |
| Test Scenario | `base / "../outside"`, `../../etc/passwd`, `CON`, `NUL` |

#### How It Was Fixed
Added `_resolve_within` using `Path.resolve().is_relative_to(resolved_base)`, enforced positive integer IDs, and hardened `slugify_name` against `..` segments and Windows reserved device names.

#### Step-by-Step Trace
| Step | What Happens in the Code | Outcome |
|---|---|---|
| 1 | Path or filename enters `_resolve_within` / `slugify_name` | Normalized via `resolve()` and regex filtering |
| 2 | Out-of-bounds paths raise `ValueError`; reserved names receive `_` prefix | Escape prevented |
| 3 | Output remains confined to intended folder | **Handled Safely** |

#### Conclusion
**Fix Verified** - Generated files stay strictly inside their output directories.

### Cross-Origin Redirect Blocking

#### Summary
| Field | Value |
|---|---|
| Issue Type | Unchecked HTTP Redirect Destination |
| Impact | Medium |
| Affected File | `maxtoota/core.py:192` |
| Test Scenario | Mock HTTP redirect ending at `https://evil.example/redirect` |

#### How It Was Fixed
Enforced `verify=True`, capped `max_redirects = 5`, and checked the final response hostname against `ALLOWED_HOSTS`.

#### Step-by-Step Trace
| Step | What Happens in the Code | Outcome |
|---|---|---|
| 1 | `fetch_page` receives response pointing to `evil.example` | Hostname extracted via `urlparse` |
| 2 | Hostname is not in `ALLOWED_HOSTS` | Response discarded and error returned |
| 3 | Downstream parser never sees off-domain content | **Handled Safely** |

#### Conclusion
**Fix Verified** - Off-domain redirects are blocked before content extraction.
