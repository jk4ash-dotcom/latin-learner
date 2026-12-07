package com.latinpoc.learner.ui

import com.latinpoc.learner.data.PackRepository

sealed interface LoadUiState {
    data object Loading : LoadUiState
    data class Error(val title: String, val detail: String) : LoadUiState
    data class Ready(val repo: PackRepository) : LoadUiState

    companion object {
        fun from(repo: PackRepository?, error: String?): LoadUiState = when {
            repo != null -> Ready(repo)
            error != null -> Error(LoadUiCopy.CATALOG_ERROR_TITLE, error)
            else -> Loading
        }
    }
}
