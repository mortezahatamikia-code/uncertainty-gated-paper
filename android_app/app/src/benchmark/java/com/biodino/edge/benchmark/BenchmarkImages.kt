package com.biodino.edge.benchmark

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import java.io.File

/**
 * Loads benchmark images: prefers adb-pushed `<externalFilesDir>/benchmark_images`
 * when present, falling back to bundled `assets/images` (benchmark build only).
 */
object BenchmarkImages {
    data class ImageRef(
        val name: String,
        private val file: File? = null,
        private val assetPath: String? = null
    ) {
        fun decode(context: Context): Bitmap {
            val bmp = if (file != null) {
                BitmapFactory.decodeFile(file.absolutePath)
            } else {
                context.assets.open(assetPath!!).use { BitmapFactory.decodeStream(it) }
            }
            return requireNotNull(bmp) { "Failed to decode benchmark image: $name" }
        }
    }

    fun list(context: Context): List<ImageRef> {
        val extDir = File(context.getExternalFilesDir(null), "benchmark_images")
        val extFiles = extDir.listFiles()?.filter {
            val l = it.name.lowercase()
            it.isFile && (l.endsWith(".jpg") || l.endsWith(".jpeg") || l.endsWith(".png"))
        }?.sortedBy { it.name }
        if (!extFiles.isNullOrEmpty()) {
            return extFiles.map { ImageRef(it.name, file = it) }
        }

        val names = context.assets.list("images") ?: emptyArray()
        return names.sorted()
            .filter { val l = it.lowercase(); l.endsWith(".jpg") || l.endsWith(".png") }
            .map { ImageRef(it, assetPath = "images/$it") }
    }
}