# Fake opener coverage (v0.1.19-poc, Critic MEDIUM #1)

`LoadUiInvariantTest` drives `PackRepository` through `loadWithOpener`, which runs the same `fromCatalog` that `PackRepository.load(context)` uses in the app. The opener is an in-memory `path -> bytes` map that records every path opened and throws `FileNotFoundException` for missing paths, the way `AssetManager.open` does.

## Covered

- Load success: catalog-first load opens only `data/catalog.json`, leaves `glossesReady` false and no book loaded.
- Load failure: missing catalog throws `IOException` naming `data/catalog.json`. Malformed catalog throws `SerializationException`.
- `ensureGlosses`: loads once and short-circuits the second call. A missing asset throws, `glossesReady` stays false, and a retry after the asset appears succeeds.
- `ensureBook`: indexes verses and chapters, and is idempotent. Prefers `.json.gz` when present, falls back to plain `.json`. A missing asset throws and leaves the book unloaded until a retry succeeds. An unknown book fails without opening any asset.
- `GlossDisplay.forToken` for null, stub, pending-phonetic and curated glosses.
- UI copy: `LoadUiCopy.CATALOG_LOADING`, `CATALOG_ERROR_TITLE`, and `errorDetail(Throwable)` (message, or `DEFAULT_ERROR_DETAIL` when null). `LatinApp` and `LatinNavGraph` read these constants, so a copy change fails a test.

## Not covered

- Compose rendering of the loading and error screens. The JVM suite has no Compose UI test, so wiring from `loadError` to the `Text` calls in `LatinNavGraph` is unverified here.
- The real `AssetManager`, `PackRepository.load` singleton caching, and `LatinApp.onCreate` on a device.
- Concurrent `ensureBook` or `ensureGlosses` callers racing on the mutexes.
- The shipped pack content. Fixtures are tiny synthetic packs, not `data/catalog.json` from `app/src/main/assets`.
