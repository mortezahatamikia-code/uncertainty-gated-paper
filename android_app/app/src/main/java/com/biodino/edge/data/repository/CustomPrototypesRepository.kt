package com.biodino.edge.data.repository

import android.content.Context
import android.util.Base64
import com.biodino.edge.data.engine.BaseSupportStats
import com.biodino.edge.data.engine.MahalanobisHead
import com.biodino.edge.data.engine.MahalanobisSolver
import com.biodino.edge.domain.model.CustomEnrolledDisease
import com.biodino.edge.domain.repository.ICustomPrototypesRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.UUID

class CustomPrototypesRepository(context: Context) : ICustomPrototypesRepository {

    private val appContext = context.applicationContext
    private val prefs = appContext.getSharedPreferences("biodino_custom_prototypes", Context.MODE_PRIVATE)
    private val weightsFile = File(appContext.filesDir, "mahalanobis_head_cache.bin")
    private val statsCacheFile = File(appContext.filesDir, "base_dino_support_stats.bin")

    private val _customPrototypes = MutableStateFlow<List<CustomEnrolledDisease>>(emptyList())
    override val customPrototypes: StateFlow<List<CustomEnrolledDisease>> = _customPrototypes.asStateFlow()

    private val _mahalanobisHead = MutableStateFlow<MahalanobisHead?>(null)
    override val mahalanobisHead: StateFlow<MahalanobisHead?> = _mahalanobisHead.asStateFlow()

    private var cachedBaseStats: BaseSupportStats? = null

    init {
        loadFromPrefs()
    }

    private fun getOrLoadBaseStats(): BaseSupportStats? {
        cachedBaseStats?.let { return it }
        return try {
            val stats = if (statsCacheFile.exists() && statsCacheFile.length() > 1024L) {
                statsCacheFile.inputStream().use { MahalanobisSolver.loadBaseSupportStats(it) }
            } else {
                val assetBytes = appContext.assets.open("base_dino_support_stats.bin").use { it.readBytes() }
                statsCacheFile.writeBytes(assetBytes)
                MahalanobisSolver.loadBaseSupportStats(assetBytes.inputStream())
            }
            cachedBaseStats = stats
            stats
        } catch (_: Exception) {
            null
        }
    }

    private fun encodeFloatArray(arr: FloatArray): String {
        if (arr.isEmpty()) return ""
        val byteBuf = ByteBuffer.allocate(arr.size * 4).order(ByteOrder.LITTLE_ENDIAN)
        byteBuf.asFloatBuffer().put(arr)
        return Base64.encodeToString(byteBuf.array(), Base64.NO_WRAP)
    }

    private fun decodeFloatArray(encoded: String): FloatArray {
        if (encoded.isEmpty()) return FloatArray(0)
        val bytes = Base64.decode(encoded, Base64.NO_WRAP)
        val floatBuf = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer()
        return FloatArray(floatBuf.remaining()).also { floatBuf.get(it) }
    }

    private fun loadCachedHead(expectedClasses: Int): MahalanobisHead? {
        if (!weightsFile.exists()) return null
        return try {
            val buf = ByteBuffer.wrap(weightsFile.readBytes()).order(ByteOrder.LITTLE_ENDIAN)
            val totalC = buf.int
            val dim = buf.int
            if (totalC != expectedClasses || totalC <= 0 || dim <= 0) return null
            val sCal = buf.float
            val healthyFlags = BooleanArray(totalC) { buf.get().toInt() != 0 }
            val biases = FloatArray(totalC) { buf.float }
            val weights = Array(totalC) { FloatArray(dim) { buf.float } }
            val centroids = Array(totalC) { FloatArray(dim) { buf.float } }
            MahalanobisHead(weights, biases, sCal, healthyFlags, centroids)
        } catch (_: Exception) {
            null
        }
    }

    private fun saveCachedHead(head: MahalanobisHead?) {
        if (head == null) {
            if (weightsFile.exists()) weightsFile.delete()
            return
        }
        val totalC = head.weights.size
        val dim = if (totalC > 0) head.weights[0].size else 384
        val byteSize = 12 + totalC + totalC * 4 + totalC * dim * 8
        val buf = ByteBuffer.allocate(byteSize).order(ByteOrder.LITTLE_ENDIAN)
        buf.putInt(totalC)
        buf.putInt(dim)
        buf.putFloat(head.sCal)
        for (h in head.healthyFlags) buf.put(if (h) 1.toByte() else 0.toByte())
        for (b in head.biases) buf.putFloat(b)
        for (row in head.weights) for (v in row) buf.putFloat(v)
        for (row in head.classCentroids) for (v in row) buf.putFloat(v)
        weightsFile.writeBytes(buf.array())
    }

    private fun recomputeAndPersistHead(items: List<CustomEnrolledDisease>) {
        if (items.isEmpty()) {
            _mahalanobisHead.value = null
            saveCachedHead(null)
            return
        }
        val base = getOrLoadBaseStats() ?: return
        val head = MahalanobisSolver.fitIncremental(base, items)
        _mahalanobisHead.value = head
        saveCachedHead(head)
    }

    private fun loadFromPrefs() {
        val raw = prefs.getString("enrolled_classes", null) ?: return
        try {
            val items = raw.split("###").filter { it.isNotBlank() }.mapNotNull { block ->
                val parts = block.split("%%%")
                if (parts.size >= 8) {
                    val embedding = decodeFloatArray(parts[7])
                    val supportEmbeddings = if (parts.size >= 9) decodeFloatArray(parts[8]) else FloatArray(0)
                    val shotCount = if (parts.size >= 10) parts[9].toIntOrNull() ?: 5 else 5
                    CustomEnrolledDisease(
                        id = parts[0],
                        commonName = parts[1],
                        hostPlant = parts[2],
                        latinTaxonomy = parts[3],
                        isHealthy = parts[4].toBoolean(),
                        primarySymptom = parts[5],
                        actionableAdvice = parts[6],
                        prototypeEmbedding = embedding,
                        supportEmbeddings = supportEmbeddings,
                        shotCount = shotCount
                    )
                } else null
            }
            _customPrototypes.value = items
            if (items.isNotEmpty()) {
                val base = getOrLoadBaseStats()
                val expectedC = (base?.numClasses ?: PathologyCatalog.NOVEL_DISEASES.size) + items.size
                val cached = loadCachedHead(expectedC)
                if (cached != null) {
                    _mahalanobisHead.value = cached
                } else if (base != null) {
                    recomputeAndPersistHead(items)
                }
            }
        } catch (_: Exception) {}
    }

    private fun saveToPrefs(items: List<CustomEnrolledDisease>) {
        val serialized = items.joinToString("###") { item ->
            listOf(
                item.id,
                item.commonName,
                item.hostPlant,
                item.latinTaxonomy,
                item.isHealthy.toString(),
                item.primarySymptom,
                item.actionableAdvice,
                encodeFloatArray(item.prototypeEmbedding),
                encodeFloatArray(item.supportEmbeddings),
                item.shotCount.toString()
            ).joinToString("%%%")
        }
        prefs.edit().putString("enrolled_classes", serialized).apply()
    }

    override fun enrollNewDisease(
        commonName: String,
        hostPlant: String,
        latinName: String,
        isHealthy: Boolean,
        symptom: String,
        advice: String,
        calibratedPrototype: FloatArray,
        supportEmbeddings: FloatArray,
        shotCount: Int
    ): CustomEnrolledDisease {
        val newItem = CustomEnrolledDisease(
            id = UUID.randomUUID().toString(),
            commonName = commonName,
            hostPlant = hostPlant,
            latinTaxonomy = latinName,
            isHealthy = isHealthy,
            primarySymptom = symptom,
            actionableAdvice = advice,
            prototypeEmbedding = calibratedPrototype,
            supportEmbeddings = supportEmbeddings,
            shotCount = shotCount
        )

        val updated = _customPrototypes.value + newItem
        _customPrototypes.value = updated
        saveToPrefs(updated)
        recomputeAndPersistHead(updated)
        return newItem
    }

    override fun deleteCustomDisease(id: String) {
        val updated = _customPrototypes.value.filter { it.id != id }
        _customPrototypes.value = updated
        saveToPrefs(updated)
        recomputeAndPersistHead(updated)
    }

    override fun clearAll() {
        _customPrototypes.value = emptyList()
        _mahalanobisHead.value = null
        prefs.edit().remove("enrolled_classes").apply()
        saveCachedHead(null)
    }
}
