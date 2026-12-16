# Safety and privacy

**Synthetic educational demonstration only. Not a medical device. Not medical advice.** The articles have no clinical validation. Never upload a real report or identify a patient. For a possible emergency contact local emergency services immediately.

## Boundaries

- The assistant is designed to explain general terms and navigate a directory. It has no diagnostic, prescribing, treatment, emergency-dispatch or appointment-approval tool. A recorded approval does not reserve a slot at a real facility.
- Emergency matches short-circuit model use. Fixed responses cover recognized personal advice and instruction-override attempts. Detection is English-oriented and incomplete. The system cannot triage.
- The generator sees JSON evidence with explicit untrusted-data instructions. Recognized injected chunks are excluded. The backend rejects invented IDs, checks topical overlap and retains complete sentences with at least 80% meaningful-word overlap. A separate model call checks retained statements. Rules reject common personal assertions and dose or instruction patterns. Empty evidence and failed checks yield no citations.
- Citations are built from selected records. Documents, their metadata and the generator can be wrong. Similar wording can reverse meaning. A second call to the same model has correlated errors. Never treat a confidence label or judge score as proof.
- Range matches are comparisons to printed text. A result outside the printed reference range has no interpretation in this application. OCR may confuse decimal points, units, columns and inequality signs. Check the original synthetic file. Discuss real results with a qualified clinician.
- Personal reports are excluded from the shared corpus. The structured parser may send unparsed lines to the configured inference server. Voice recognition may use a browser vendor service. Do not dictate private details.

## Controls and remaining risks

JWT subjects resolve to active accounts on each request. Argon2 hashes protect passwords. Browser session storage is readable by scripts, so preventing script injection matters. Use short token lifetimes, TLS and a separate frontend CSP in a network deployment. Logout clears the browser token. A stolen token can remain valid until expiry or account removal.

The API uses explicit origins and hosts, response headers, IP and account limits, login backoff, owner checks and admin roles. nginx replaces forwarded headers. Keep Uvicorn private behind that trusted proxy. Limits reset on restart. Local storage has no application-level encryption. File and SQL deletion are separate operations and backups need their own expiry policy.

Random file paths, MIME and signature checks, a 30-page cap and image limits reduce exposure. These checks do not replace malware scanning, isolated conversion workers, resource quotas or reviewed sources. Public URL import disables redirects and proxies and checks resolved addresses before connecting. Use an outbound allowlist for an exposed service.

Logs contain request IDs, route templates, status and duration. Query previews default off. Enabling them allows limited text after heuristic filtering and could still expose sensitive content. Flagged review stores safe refusal text or a withheld marker. Admin actions leave audit events. Review operational logs, database retention and incident procedures before any deployment.

## Demo content

All 25 Markdown articles are original educational examples. Reference checks included [MedlinePlus CBC](https://www.medlineplus.gov/lab-tests/complete-blood-count-cbc/), [metabolic panel](https://www.medlineplus.gov/ency/article/003468.htm), [cholesterol](https://medlineplus.gov/lab-tests/cholesterol-levels/), [A1c](https://medlineplus.gov/lab-tests/hemoglobin-a1c-hba1c-test/) and [TSH](https://www.medlineplus.gov/lab-tests/tsh-thyroid-stimulating-hormone-test/). These organizations do not endorse the demo. Review licensing, currency, authorship and reuse terms before importing a public source.
