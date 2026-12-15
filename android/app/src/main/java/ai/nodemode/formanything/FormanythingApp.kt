package ai.nodemode.formanything

import android.app.Application

class FormanythingApp : Application() {
    val engine: Engine by lazy { Engine(this) }
}
