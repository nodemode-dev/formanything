package ai.nodemode.formanything

import android.content.Context
import android.content.Intent
import java.io.File

object Files {
    private const val SHARED_MAX = 2000

    fun home(context: Context): File = context.filesDir.canonicalFile

    fun sharedText(intent: Intent?): String? {
        if (intent == null || intent.action != Intent.ACTION_SEND || intent.type?.startsWith("text/") != true) return null
        val text = intent.getStringExtra(Intent.EXTRA_TEXT)?.trim().orEmpty()
        return text.takeIf { it.isNotEmpty() }?.take(SHARED_MAX)
    }
}
