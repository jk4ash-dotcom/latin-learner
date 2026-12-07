package com.latinpoc.learner

import com.latinpoc.learner.TestPacks.fakeAssets
import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.concurrent.atomic.AtomicInteger
import kotlin.coroutines.CoroutineContext

class LoadOnSeamTest {

    private class CountingDispatcher : CoroutineDispatcher() {
        val dispatches = AtomicInteger()

        override fun dispatch(context: CoroutineContext, block: Runnable) {
            dispatches.incrementAndGet()
            block.run()
        }
    }

    @Test
    fun loadOn_runsTheLoadEnsureBookAndEnsureGlossesOnTheGivenDispatcher() = runBlocking {
        val io = CountingDispatcher()
        val repo = PackRepository.loadOn(io, fakeAssets().opener)
        val afterLoad = io.dispatches.get()
        assertTrue(afterLoad >= 1)

        repo.ensureBook("Gen")
        val afterBook = io.dispatches.get()
        assertTrue(afterBook > afterLoad)

        repo.ensureGlosses()
        assertTrue(io.dispatches.get() > afterBook)
    }

    @Test
    fun loadOn_alreadyLoadedBookDoesNotLoadAgain() = runBlocking {
        val io = CountingDispatcher()
        val assets = fakeAssets()
        val repo = PackRepository.loadOn(io, assets.opener)
        repo.ensureBook("Gen")
        val opensAfterFirst = assets.opens.size

        repo.ensureBook("Gen")

        assertEquals(opensAfterFirst, assets.opens.size)
    }
}
