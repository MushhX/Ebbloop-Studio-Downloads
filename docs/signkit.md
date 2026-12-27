# SignKit 1.1.0 (Ebbloop 0.6.9-alpha)

Local signing and verification tools. No signing server, certificate authority, App Store identity or private-key API is added to the browser. Studio includes a browser-only detached-signature verifier; the CLI performs signing.

## Detached signatures (Windows, Linux, macOS)

- `ebb signkit key-create signing.key signing.pub` creates a new encrypted Ed25519 key and a public key.
- `ebb signkit sign archive.zip signing.key archive.sig.json` signs the file's SHA-256 digest and byte size in the SignKit v1 domain.
- `ebb signkit verify archive.zip archive.sig.json signing.pub` checks integrity and the supplied public key.
- `ebb signkit manifest . release-manifest.json app.exe app.apk` builds a bounded, canonical manifest of explicitly selected files.
- Sign the manifest using `sign`, then use `ebb signkit verify-batch . release-manifest.json manifest.sig.json signing.pub`.
- `ebb signkit certificate certificate.pem` reads one X.509 PEM or DER certificate, reports validity, SHA-256 fingerprint and code-signing usage. This does not establish a trusted certificate chain.

Key creation/signing read a passphrase from stdin (12–1024 bytes for Ed25519); use a secret manager or protected input stream. Do not type secrets into command arguments, scripts, logs, or repository files. Store keys in a private folder with appropriate ACLs; on Windows, Unix mode bits do not establish ACL protection. Back up keys securely. Keys are encrypted with AES-256-GCM and PBKDF2-SHA256 (600,000 iterations); public keys must be authenticated separately. No overwriting of output files. Detached signatures do not replace platform-native signatures.

## Android (APK and AAB)

Provide absolute local paths to trusted JDK executables and Android SDK apksigner.jar. Only explicitly named keys are used; a new password-protected RSA keystore is optional. The Android commands read two newline-separated passwords (keystore, key) on stdin, not as command arguments.

```text
ebb signkit android-key-create <keytool> <new.jks> <alias> <CN=Name>
ebb signkit apk-sign <java> <apksigner.jar> <aligned.apk> <new.apk> <keystore> <alias>
ebb signkit apk-verify <java> <apksigner.jar> <file.apk>
ebb signkit aab-sign <jarsigner> <input.aab> <new.aab> <keystore> <alias>
ebb signkit aab-verify <jarsigner> <file.aab>
```

Align the APK before signing. APK verification gives actual signer SHA-256 fingerprints; compare them to the intended signer before releasing. Use the same key for app updates. AAB verification covers the JAR signature, not Play Console acceptance or bundle structure; strict verification is reported separately. Play App Signing and any upload keys remain under the developer's control.

## Windows Authenticode

```text
ebb signkit windows-sign <signtool.exe> <input.exe|msi|dll> <new-file> <certificate-SHA1>
ebb signkit windows-verify <signtool.exe> <file>
```

Requires a usable certificate in CurrentUser\My. Signing is real Authenticode SHA256; the separate native policy verification determines trust. A test/self-signed certificate is not generally trusted by Windows, and SmartScreen reputation is not guaranteed. This command does not create publisher trust, add root certificates, or request a timestamp. Use a valid signing certificate and an authorized timestamping workflow as required.

## iOS IPA

```text
ebb signkit ipa-sign <codesign> <input.ipa> <new.ipa> <identity-SHA1> <profile.mobileprovision> <entitlements.plist>
ebb signkit ipa-verify <codesign> <file.ipa>
```

Requires macOS, Apple codesign, an appropriate identity in Keychain, matching provisioning profile and entitlements. Already signed nested components must be correct. The tool uses a bounded staging area and verifies the app signature; it does not validate installation eligibility, obtain an Apple identity, distribute to arbitrary devices or renew a profile. With a free Apple Personal Team, Apple requires periodic renewal (normally seven days). Re-signing is not a permanent public-distribution mechanism. Actual Mac/iPhone execution is still required for validation.

## Ebbloop language

Install the offline package using `ebb i signkit@1.0.0 --offline --registry <local-registry>`. The core builtin `verifySignKitDigest(digest, size, signatureHex, publicKeyHex)` performs real Ed25519 verification. SignKit exposes `signingArtifactFormat`, `reviewCertificateExpiry`, `reviewSigningEvidence`, and `reviewSigningBatch`; the caller supplies the pinned public key and any separate platform-trust evidence. The language never receives private keys. A valid detached signature alone never establishes Apple, Google or Microsoft trust.

## SignKit 1.1.0: advanced workflows

Run `ebb signkit --help` for grouped commands, or `ebb signkit doctor` to discover local tool candidates and stable Android build-tools. Discovery does not execute tools, prove that they are trusted, or inspect credentials.

### Key recovery and password rotation
- `key-inspect <public>` reports the SHA-256 of the raw Ed25519 public key. Distribute this fingerprint via a separate trusted channel.
- `key-public <encrypted-key> <new-public>` re-derives a public key from an encrypted private key. The passphrase is read from stdin. No private material is exported.
- `key-rewrap <encrypted-key> <new-key>` reads old and new passphrases on two separate lines, creates a new encrypted envelope with fresh salt/nonce and retains the original key and public identity. It does not revoke or delete the original.
- `digest <file>` hashes an artifact without signing, up to 4 GiB.
- `verify-pin <file> <signature> <public> <SHA256>` additionally requires an independently known fingerprint of the public key.
- `verify-quorum <file> <minimum> <signature> <public> ...` requires at least the threshold of distinct signer keys, and all supplied pairs must validate. For release gates, prefer separately pinned fingerprints.

### Exact distribution and multi-person approval
Place the release files in a dedicated directory and keep keys, manifests and signature documents outside it.

```text
ebb signkit manifest-tree release release-manifest.json
ebb signkit sign release-manifest.json alice.key alice.sig.json
ebb signkit sign release-manifest.json bob.key bob.sig.json
ebb signkit verify-release release release-manifest.json 2 alice.sig.json alice.pub ALICE_SHA256 bob.sig.json bob.pub BOB_SHA256
```

The exact tree includes all regular files, rejects symlinks, case-insensitive duplicates and unlisted injections (maximum 64 files, 512 entries, 8 GiB total). A manifest authenticates file names, byte sizes and content hashes, not filesystem permissions or empty directories. `verify-batch-exact` provides the single-signer variant. This is a local release gate, not a publisher or deployment service.

### Native Android workflow
`android-key-create-pkcs12 <keytool> <new.p12> <alias> <CN=Name>` creates a password-protected RSA keystore using PKCS12; pass two identical passwords. JKS remains supported. `android-key-info` and `android-key-export-cert` read a single store password and reveal only public certificate evidence. New outputs cannot replace existing files.

`apk-verify-pin` verifies an isolated APK snapshot, compares the complete set of actual signer SHA-256 certificate fingerprints and returns the verified artifact digest. `apk-compare-signers` verifies both APKs and requires identical signer sets; this is a conservative continuity check, not a guarantee of update eligibility, package-name/version compatibility or supported signer rotation lineage.

`aab-verify-pin <jarsigner> <keytool> <file.aab> <SHA256...>` verifies the JAR signature and rejects unsigned entries, then inspects actual signing-leaf certificates. Pin checks require exact signer sets. JAR verification is not Play Console admission, bundle structure validation or Android installation evidence.

### Windows
`windows-inspect <powershell> <file>` reports native Authenticode status and the signer's SHA-256 fingerprint on a local snapshot. `windows-verify-pin` accepts only a native Valid status and the independently supplied fingerprint. Use an explicit trusted Windows PowerShell executable. Self-signed signatures remain untrusted. Neither command modifies trust stores.

### iOS metadata (Windows, Linux and macOS)
- `ipa-inspect <file.ipa>` reads XML or binary Info.plist, executable architecture hint, version/build, minimum OS, signature-resource and embedded-profile presence. These are inspection facts, never proof of signature authenticity.
- `profile-inspect <file.mobileprovision>` extracts the bounded DER CMS plist, reports dates, application identifier, distribution-type hint, and the number (not identifiers) of provisioned devices. CMS signature and Apple authority are **not verified**.
- `ipa-preflight <file.ipa> <profile.mobileprovision>` checks current profile dates and application identifier compatibility. It cannot verify certificate match, device eligibility, Apple trust, entitlements compatibility or installation success.
- `ipa-sign` and `ipa-verify` still require macOS, authorized Apple credentials and valid signing configuration. Free personal-team signing generally expires after seven days. No automatic Apple account access or certificate issuance is performed.

### Language and Studio
SignKit 1.1.0 retains all four 1.0.0 exports and adds:
- `reviewSignerPins`: exact normalized sets of distinct SHA-256 fingerprints.
- `reviewCertificateWindow`: not yet valid, expired, expiring, or valid.
- `reviewSigningQuorum`: actual Ed25519 verification for multiple pinned keys, one artifact digest and byte size.
- `reviewArtifactIdentity`: precise equality of SHA-256 and size evidence.

The Studio Ecosystem page provides an offline visual Ed25519 verifier for original artifact (up to 64 MiB), canonical JSON signature, public key and independently obtained fingerprint. Files remain in the browser; it has no private-key field, upload endpoint or signing endpoint. Larger artifacts and native signing use the CLI. This is not a native APK/IPA/Authenticode verifier.

### Trust boundaries
Certificate-chain verification uses only explicitly provided roots and intermediates; no system roots or network revocation checks are claimed. A native signature, pinned identity, a matching manifest and an OS trust result are distinct types of evidence. A valid signature does not establish that the signed software is safe.
