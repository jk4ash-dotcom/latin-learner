package com.latinpoc.learner

import kotlinx.coroutines.CancellationException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertSame
import org.junit.Assert.assertThrows
import org.junit.Test
import java.io.IOException

class RunCatchingCancellableTest {

    @Test
    fun success_isWrapped() {
        assertEquals(7, runCatchingCancellable { 7 }.getOrNull())
    }

    @Test
    fun ordinaryFailure_isCaptured() {
        val boom = IOException("boom")

        assertSame(boom, runCatchingCancellable { throw boom }.exceptionOrNull())
    }

    @Test
    fun cancellation_isRethrownNotCaptured() {
        assertThrows(CancellationException::class.java) {
            runCatchingCancellable { throw CancellationException("cancelled") }
        }
    }
}
