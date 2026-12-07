package com.latinpoc.learner

import android.app.Application
import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.runBlocking
import org.junit.After
import org.junit.Assert.assertNotSame
import org.junit.Assert.assertSame
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], application = Application::class)
class PackRepositoryLoadCacheTest {

    @Before
    @After
    fun resetSingleton() = PackRepository.clearInstanceForTests()

    @Test
    fun load_returnsTheSameInstanceOnEveryCall() = runBlocking {
        val context = RuntimeEnvironment.getApplication()

        val first = PackRepository.load(context)
        val second = PackRepository.load(context)

        assertSame(first, second)
    }

    @Test
    fun load_concurrentFirstCalls_shareOneInstance() = runBlocking {
        val context = RuntimeEnvironment.getApplication()

        repeat(25) {
            PackRepository.clearInstanceForTests()
            val gate = CompletableDeferred<Unit>()
            val calls = List(16) { async(Dispatchers.Default) { gate.await(); PackRepository.load(context) } }
            gate.complete(Unit)
            val repos = calls.awaitAll()

            repos.forEach { assertSame(repos.first(), it) }
        }
    }

    @Test
    fun clearInstanceForTests_forcesAFreshLoad() = runBlocking {
        val context = RuntimeEnvironment.getApplication()
        val first = PackRepository.load(context)

        PackRepository.clearInstanceForTests()

        assertNotSame(first, PackRepository.load(context))
    }
}
