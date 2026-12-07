package com.latinpoc.learner.ui

object LoadUiCopy {
    const val CATALOG_LOADING = "Loading Latin catalog…"
    const val CATALOG_ERROR_TITLE = "Could not load catalog"
    const val DEFAULT_ERROR_DETAIL = "Failed to load pack"

    fun errorDetail(error: Throwable): String = error.message ?: DEFAULT_ERROR_DETAIL
}
