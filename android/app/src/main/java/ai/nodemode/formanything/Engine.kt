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
private const val MODULE = "formanything_android"

class Engine(private val context: Context) {
    data class Address(val origin: String, val key: String)

    private val worker = Executors.newSingleThreadExecutor { task -> Thread(task, "formanything-python").apply { isDaemon = true } }
    private val main = Handler(Looper.getMainLooper())
    private val waiting = mutableListOf<(Result<Address>) -> Unit>()
    private var outcome: Result<Address>? = null
    private var starting = false

    private fun alive(): Boolean = runCatching { Python.getInstance().getModule(MODULE).callAttr("alive").toBoolean() }.getOrDefault(false)

    private fun watch() {
        Thread({
            while (alive()) Thread.sleep(WATCH_MS)
            main.post {
                outcome = null
                EngineProvider.clear()
            }
        }, "formanything-watch").apply { isDaemon = true }.start()
    }

    fun windowScript(done: (String) -> Unit) {
        worker.execute {
            val script = runCatching { Python.getInstance().getModule(MODULE).callAttr("window_script").toString() }.getOrDefault("")
            main.post { done(script) }
        }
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
                    if (!alive()) runCatching { Python.getInstance().getModule(MODULE).callAttr("stop") }
                    Python.getInstance().getModule(MODULE)
                        .callAttr("start", Files.home(context).absolutePath, key).toString()
                } finally {
                    key.fill(0)
                }
                val parts = said.split("\n", limit = 2)
                require(parts.size == 2 && parts[0].startsWith("http://127.0.0.1:")) { "the engine gave no address" }
                EngineProvider.publish(parts[0], parts[1], MCP_PATH)
                Address(parts[0], parts[1])
            }
            if (result.isFailure) EngineProvider.clear()
            main.post {
                outcome = result.takeIf { it.isSuccess }
                if (result.isSuccess) watch()
                starting = false
                val calls = waiting.toList()
                waiting.clear()
                calls.forEach { it(result) }
            }
        }
    }
}
