# Test coverage for the load and UI paths (v0.1.19-poc Critic MEDIUM #1, extended in v0.1.20-poc)

Everything below runs in `./gradlew testDebugUnitTest`. Pack loading goes through `PackRepository.loadWithOpener`, which runs the same `fromCatalog` that `PackRepository.load(context)` uses. The fake opener is an in-memory `path -> bytes` map that records every path opened and throws `FileNotFoundException` for missing paths, the way `AssetManager.open` does.

## Covered

- **Load success and failure** (`LoadUiInvariantTest`, fake opener over a tiny synthetic pack): catalog-first load opens only `data/catalog.json` and leaves glosses and books cold. A missing catalog throws `IOException` naming the asset. A malformed catalog throws `SerializationException`.
- **`ensureGlosses` and `ensureBook`** (same test class): load once and short-circuit, fail without marking ready, succeed on retry, reject an unknown book without opening assets, and prefer the `.json.gz` asset over plain `.json` when both exist (the gz and plain fixtures differ in content, so the test sees which one was read).
- **Shipped pack** (`ShippedPackLoadTest`, real `app/src/main/assets`, gzip-only): glosses load and resolve the first gloss of Gen.1.1, and Genesis loads with verse and chapter lookup.
- **UI state** (`LoadUiStateTest`): `LoadUiState.from(repo, error)` gives Loading, Error(title, detail) or Ready, and a repository wins over a stale error.
- **Loader** (`CatalogLoaderTest`): `CatalogLoader` publishes the error detail when the load throws, `DEFAULT_ERROR_DETAIL` when the exception has no message, and the repository on success, then warms glosses. A gloss warm-up failure keeps the repository, raises no error and does not cancel the loader.
- **Screens** (`NavGraphUiTest`, Robolectric and Compose): `LatinNavHost` shows the loading text for Loading, the error title and detail for Error, and Home for Ready. `LatinNavGraph` run against the real `LatinApp` loads the shipped pack through the Robolectric AssetManager (an emulated one over `src/main/assets`, not a device) to Home. The book, chapter and verse screens show `DEFAULT_ERROR_DETAIL` when the load throws an exception with no message.
- **Catalog failure through the real app** (`CatalogFailureAppTest`, Robolectric): a `LatinApp` subclass whose `loadRepository()` throws drives `LatinApp.loadError` and `LatinNavGraph` to the error screen, so an endless spinner on a catalog failure fails the test.
- **Verse gloss retry** (`NavGraphUiTest`): with the glosses asset missing, the verse screen shows the load error instead of "[no gloss]" words.
- **`load(context)` caching** (`PackRepositoryLoadCacheTest`, Robolectric): sequential calls and 25 rounds of 16 gated concurrent first calls return one instance.
- **Book publication** (`PackRepositoryConcurrencyTest`): three reader threads check that no book already loaded ever vanishes from `isBookLoaded`, `verse`, `chaptersFor` or `versesInChapter` while 4,000 books load. The loader publishes an immutable snapshot, so the check holds. It is a stress test, so it is probabilistic: it killed the in-place-`HashMap` mutant in 3 of 3 runs.
- **Asset safety** (`AssetSafetyTest`): catalog asset paths with `..`, a leading `/` or a backslash are rejected before any asset opens. Assets over `MAX_ASSET_BYTES` (32 MiB decompressed, plain or gzip) fail with `AssetTooLargeException` naming the asset, and do not fall back to the next candidate.
- **Cancellation** (`RunCatchingCancellableTest`, `CatalogLoaderTest`): a cancelled catalog load raises no error and publishes no repository.
- `GlossDisplay.forToken` for null, stub, pending-phonetic and curated glosses, and `LoadUiCopy.errorDetail`.

## Not covered

- Book, chapter and verse loading text ("Loading <book>…", spinner-only chapter and verse screens) is still inline in `NavGraph.kt`. Only the catalog stage text lives in `LoadUiCopy`, and the book, chapter and verse screens are tested only for their error text.
- Cancellation inside the `NavGraph` `LaunchedEffect`s. Those effects write to state that leaves the composition with them, so swallowing a cancellation there is not observable. The same holds for the gloss warm-up in `CatalogLoader`.
- A device or emulator launch. The box has no `/dev/kvm`.
- Pack content correctness. `PackSanityTest` owns that.
