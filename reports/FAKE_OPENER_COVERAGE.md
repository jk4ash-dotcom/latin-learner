# Test coverage for the load and UI paths (v0.1.19-poc, Critic MEDIUM #1)

Everything below runs in `./gradlew testDebugUnitTest`. Pack loading goes through `PackRepository.loadWithOpener`, which runs the same `fromCatalog` that `PackRepository.load(context)` uses. The fake opener is an in-memory `path -> bytes` map that records every path opened and throws `FileNotFoundException` for missing paths, the way `AssetManager.open` does.

## Covered

- **Load success and failure** (`LoadUiInvariantTest`, fake opener over a tiny synthetic pack): catalog-first load opens only `data/catalog.json` and leaves glosses and books cold. A missing catalog throws `IOException` naming the asset. A malformed catalog throws `SerializationException`.
- **`ensureGlosses` and `ensureBook`** (same test class): load once and short-circuit, fail without marking ready, succeed on retry, reject an unknown book without opening assets, and prefer the `.json.gz` asset over plain `.json` when both exist (the gz and plain fixtures differ in content, so the test sees which one was read).
- **Shipped pack** (`ShippedPackLoadTest`, real `app/src/main/assets`, gzip-only): glosses load and resolve the first gloss of Gen.1.1, and Genesis loads with verse and chapter lookup.
- **UI state** (`LoadUiStateTest`): `LoadUiState.from(repo, error)` gives Loading, Error(title, detail) or Ready, and a repository wins over a stale error.
- **Loader** (`CatalogLoaderTest`): `CatalogLoader` publishes the error detail when the load throws, `DEFAULT_ERROR_DETAIL` when the exception has no message, and the repository on success, then warms glosses. A gloss warm-up failure keeps the repository, raises no error and does not cancel the loader.
- **Screens** (`NavGraphUiTest`, Robolectric and Compose): `LatinNavHost` shows the loading text for Loading, the error title and detail for Error, and Home for Ready. `LatinNavGraph` run against the real `LatinApp` loads the shipped pack through the real `AssetManager` to Home. The book, chapter and verse screens show `DEFAULT_ERROR_DETAIL` when the load throws an exception with no message.
- `GlossDisplay.forToken` for null, stub, pending-phonetic and curated glosses, and `LoadUiCopy.errorDetail`.

## Not covered

- Book, chapter and verse loading text ("Loading <book>…", spinner-only chapter and verse screens) is still inline in `NavGraph.kt`. Only the catalog stage text lives in `LoadUiCopy`, and the book, chapter and verse screens are tested only for their error text.
- The catalog error path through `LatinNavGraph` and the real `LatinApp`. The failure half is tested at `CatalogLoader` and `LatinNavHost` separately, and the wiring between them is the one-line `LoadUiState.from(repo, loadError)` call in `LatinNavGraph`, which only the success path exercises.
- `PackRepository.load(context)` singleton caching. The real-app test loads once and does not check that a second call returns the same instance.
- Concurrent `ensureBook` or `ensureGlosses` callers racing on the mutexes, and unsynchronised reads of `books` and `bookIndex` (Critic L-3).
- Pack content correctness. `PackSanityTest` owns that.
