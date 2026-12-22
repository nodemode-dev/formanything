package ai.nodemode.formanything

import android.content.Context
import android.os.Handler
import android.os.Looper
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.util.concurrent.Executors

private const val MCP_PATH = "/mcp"
private const val KEY_ALIAS = "formanything-secrets"
private const val WATCH_MS = 3000L

class Engine(private val context: Context) {
    data class Address(val origin: String, val key: String)

    private val worker = Executors.newSingleThreadExecutor { task -> Thread(task, "formanything-python").apply { isDaemon = true } }
    private val main = Handler(Looper.getMainLooper())
    private val waiting = mutableListOf<(Result<Address>) -> Unit>()
    private var outcome: Result<Address>? = null
    private var starting = false

    private fun watch() {
        Thread({
            val module = runCatching { Python.getInstance().getModule("formanything_android") }.getOrNull()
            while (module != null && runCatching { module.callAttr("alive").toBoolean() }.getOrDefault(false)) {
                Thread.sleep(WATCH_MS)
            }
            EngineProvider.clear()
        }, "formanything-watch").apply { isDaemon = true }.start()
    }

    fun whenReady(done: (Result<Address>) -> Unit) {
        outcome?.let { done(it); return }
        waiting.add(done)
        if (starting) return
        starting = true
        worker.execute {
            val result = runCatching {
                val key = FormSecretKey.load(context, KEY_ALIAS)
                val said = try {
                    if (!Python.isStarted()) Python.start(AndroidPlatform(context))
                    Python.getInstance().getModule("formanything_android")
                        .callAttr("start", Files.home(context).absolutePath, key).toString()
                } finally {
                    key.fill(0)
                }
                val parts = said.split("\n", limit = 2)
                require(parts.size == 2 && parts[0].startsWith("http://127.0.0.1:")) { "the engine gave no address" }
                EngineProvider.publish(parts[0], parts[1], MCP_PATH)
                Address(parts[0], parts[1])
            }
            if (result.isFailure) EngineProvider.clear() else watch()
            main.post {
                outcome = result
                starting = false
                val calls = waiting.toList()
                waiting.clear()
                calls.forEach { it(result) }
            }
        }
    }
}
