package app.pwhs.blockads.utils

import android.content.Context

/**
 * Luma Shield's offline build intentionally ships without the Sentry SDK.
 * Retained as a source-compatible no-op while upstream callers are removed.
 */
object CrashReportingManager {
    @Suppress("UNUSED_PARAMETER")
    fun toggleSentry(context: Context, isEnabled: Boolean) = Unit
}
