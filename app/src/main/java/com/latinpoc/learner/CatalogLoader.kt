package com.latinpoc.learner

import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.ui.LoadUiCopy
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class CatalogLoader(
    private val scope: CoroutineScope,
    private val load: suspend () -> PackRepository
) {
    private val _repository = MutableStateFlow<PackRepository?>(null)
    val repository: StateFlow<PackRepository?> = _repository.asStateFlow()

    private val _loadError = MutableStateFlow<String?>(null)
    val loadError: StateFlow<String?> = _loadError.asStateFlow()

    fun start(): Job = scope.launch {
        runCatchingCancellable { load() }
            .onSuccess { repo ->
                _repository.value = repo
                launch {
                    runCatchingCancellable { repo.ensureGlosses() }
                }
            }
            .onFailure { _loadError.value = LoadUiCopy.errorDetail(it) }
    }
}
