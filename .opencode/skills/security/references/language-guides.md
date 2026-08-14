# Language security guide routing

Use this file only after repository manifests establish the languages and
runtime versions in scope. Treat these URLs as discovery anchors, not cached
evidence. Fetch the current primary page and record its displayed version or
update date. Load only applicable sources.

## Baseline

- Web/application review: OWASP Secure Code Review Cheat Sheet
  `https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html`
- Weakness identifiers and root-cause mapping: MITRE CWE
  `https://cwe.mitre.org/`

## Language routes

- Python: OpenSSF Secure Coding Guide for Python
  `https://best.openssf.org/Secure-Coding-Guide-for-Python/`; also use the
  pinned Python line's standard-library security warnings at
  `https://docs.python.org/<major.minor>/library/security_warnings.html`.
- Java/JVM: Oracle Secure Coding Guidelines for Java SE
  `https://www.oracle.com/java/technologies/javase/seccodeguide.html`; use SEI
  CERT Java rules when a precise rule mapping is useful:
  `https://cmu-sei.github.io/secure-coding-standards/sei-cert-oracle-coding-standard-for-java/`.
- C#/.NET: Microsoft .NET secure coding guidelines
  `https://learn.microsoft.com/en-us/dotnet/standard/security/secure-coding-guidelines`;
  follow links to the target framework/version documentation.
- Go: OWASP Go Secure Coding Practices
  `https://devguide.owasp.org/en/05-implementation/01/documentation/02-go-scp/`;
  confirm security-sensitive APIs against the target Go release docs.
- C and C++: current SEI CERT coding standards
  `https://wiki.sei.cmu.edu/confluence/display/seccode/SEI+CERT+Coding+Standards`;
  for build hardening, use OWASP C-Based Toolchain Hardening
  `https://cheatsheetseries.owasp.org/cheatsheets/C-Based_Toolchain_Hardening_Cheat_Sheet.html`.
- Rust: ANSSI Programming Rules to Develop Secure Applications with Rust
  `https://messervices.cyber.gouv.fr/guides/en-4737`; confirm compiler behavior
  and mitigations against the target Rust documentation, including
  `https://doc.rust-lang.org/rustc/exploit-mitigations.html` when relevant.

For JavaScript/TypeScript, Ruby, PHP, Kotlin, Swift, or another language not
listed above, search the language/runtime owner's current security documentation
and OWASP guidance for the relevant framework. Do not substitute an unofficial
blog when a primary source exists.

## Evidence contract

For each source actually used, record:

```yaml
language: Python
project_target: "3.12"
guide: OpenSSF Secure Coding Guide for Python
guide_version_or_date: value displayed by source
source: exact primary URL and relevant section/rule
retrieved: YYYY-MM-DD
applicability: why this rule applies to reviewed code
confidence: verified | unresolved
```

Map a validated finding to a guide rule and CWE only when the mapping is
supported. A violated checklist rule is not itself a finding; the repository
must still contain a reachable security failure path.
