# v0.1.20-poc release notes

Cleanup batch on top of v0.1.19-poc (b3636db). Content is unchanged: no pack, gloss or catalog edits, and `reports/SCRIBA_OPEN_QUESTIONS.md` is byte-identical. The About line reads "App 0.1.20-poc · pack 0.1.18-poc".

## Critic follow-ups (REVIEW-latin-b3636db-20261206)

- **L-1** `LatinApp.loadRepository()` is now an overridable seam. `CatalogFailureAppTest` runs `LatinNavGraph` against a `LatinApp` whose load throws and asserts the error screen, so the `LatinApp.loadError` forward and the `LoadUiState.from(repo, loadError)` call are both pinned.
- **L-2** `NavGraphUiTest` pins the verse screen's `ensureGlosses()` retry: with the glosses asset missing, the screen shows the load error instead of "[no gloss]" words.
- **M12** `PackRepositoryLoadCacheTest` checks that `load(context)` returns one instance, including 25 rounds of 16 gated concurrent first calls. It passed without a code change.
- **Wording** `FAKE_OPENER_COVERAGE.md` now says "Robolectric AssetManager" and lists what the new tests cover.
- **Cancellation** `runCatchingCancellable` rethrows `CancellationException`. It replaces `runCatching` in `CatalogLoader` and the three `NavGraph` effects. A cancelled catalog load no longer publishes an error.
- **L-3 (old)** `PackRepository` publishes loaded books as one immutable `Map<String, LoadedBook>` snapshot in a `@Volatile` field, replacing the two mutable maps that the UI read without a lock. The linear-scan fallbacks in `verse` and `versesInChapter` are gone because pack and index now publish together.

## Argus lows

- **T2** Catalog asset paths with a `..` segment, a leading `/` or a backslash are rejected in `assetCandidates` with "Unsafe asset path in catalog: ...", before any asset opens.
- **T3** `decodePossiblyGzipped` stops at `MAX_ASSET_BYTES` (32 MiB decompressed, about 7 times the largest shipped asset, Genesis at 4.4 MB) and throws `AssetTooLargeException` naming the asset. The error does not fall through to the next candidate. A shipped-asset test shows the new reader returns the same text as a plain gunzip for every `.gz` asset.
- **T5** `gradle/verification-metadata.xml` holds SHA-256 checksums for 421 components (build, lint and unit-test classpaths and plugins), and `gradle-wrapper.properties` pins `distributionSha256Sum` for Gradle 8.9 (checked against services.gradle.org). A one-character edit to one checksum fails the build with "Dependency verification failed". To refresh after a dependency bump: `./gradlew --write-verification-metadata sha256 assembleDebug assembleRelease lintRelease lintDebug testDebugUnitTest`. Signature verification is off. Robolectric downloads its `android-all` jar at test time outside Gradle, so that download is unverified.

## lintRelease

`lintRelease` now reports 0 errors (5 warnings, unchanged), down from 2.

- `InitializationProvider`: `startup-runtime` is only a runtime dependency of emoji2, so lint could not find the class the manifest overrides. `compileOnly("androidx.startup:startup-runtime:1.1.1")` fixes that. It is the version Gradle already resolves, and the release APK entry list is identical to b3636db.
- `ProfileInstallReceiver`: profileinstaller is excluded in Gradle, so the class is absent on purpose. The receiver's `tools:node="remove"` stays as a guard if the exclude is dropped, with `tools:ignore="MissingClass"` on it.

## Not in this release

- Argus T1 (signing and the release keystore). It needs James's own OK.
- Any Latin content. Scriba's accuracy review comes as a separate batch.

## Release proof

- Release APK entry list is identical to b3636db, and the merged manifest differs only in versionCode 20 to 21 and versionName 0.1.19-poc to 0.1.20-poc. `aapt dump permissions` shows only `DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`, no INTERNET, and `allowBackup` is still false.
- Not tested on a device. The box has no emulator.
- Mutation results: `tools/run_mutants_0_1_20.py`, summary in `reports/test_0.1.20.log`.
