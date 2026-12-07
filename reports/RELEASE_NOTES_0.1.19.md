# v0.1.19-poc release notes

Content is unchanged from v0.1.18-poc (pack content 436fb68, Wave 12 Gen1–3 Scriba FULL residual). The About line reads "App 0.1.19-poc · pack 0.1.18-poc" because `catalog.json` still carries 0.1.18-poc.

## Critic item #1 (JVM tests for the load and UI paths)

- Fake-opener tests for `PackRepository` load success and failure, `ensureGlosses`, `ensureBook` and gzip preference.
- A test over the shipped gzip-only assets in `app/src/main/assets`.
- `LoadUiState.from(repo, error)` and `CatalogLoader` (moved out of `LatinApp`), tested directly, plus Robolectric Compose tests of the loading, error and Ready screens and of `LatinNavGraph` against the real app.
- The book, chapter and verse screens now show `LoadUiCopy.errorDetail(it)`, so an exception with no message no longer leaves the spinner running forever.
- What is and is not covered: `reports/FAKE_OPENER_COVERAGE.md`.
- Status: Critic and Argus gate this commit. The item stays open until Critic re-gates.

## Build notes

- Unit-test dependencies added: Robolectric 4.14.1 and Compose `ui-test-junit4`. `ui-test-manifest` is `debugImplementation` only, so the release APK is unaffected.
- `lintRelease` fails with 2 errors, the same 2 as on c73b445: `MissingClass` for `androidx.startup.InitializationProvider` (AndroidManifest.xml:31) and for `androidx.profileinstaller.ProfileInstallReceiver` (:44). The manifest is unchanged in this release. Argus's lane.
