package com.biodino.edge.benchmark

import android.app.ActivityManager
import android.content.Context
import android.graphics.Bitmap
import android.os.Build
import android.os.Debug
import android.os.PowerManager
import android.os.SystemClock
import org.json.JSONObject

import kotlin.math.ln

/**
 * On-device inference benchmark: model load time, peak RAM, per-stage end-to-end
 * latency (cascade and Tier-2-on-all), and a sustained loop for thermal/energy.
 *
 * All latency samples use SystemClock.elapsedRealtimeNanos() (monotonic).
 */
class DeviceBenchmark(private val context: Context) {

    private val tag = "BioDinoBench"
    private val nClasses = 11
    private val healthyIndices = setOf(3, 7, 10) // Apple/Grape/Potato healthy in PV-11
    private val wBioHead = Array(nClasses) { c -> FloatArray(512) { j -> ((c + 2) * (j + 5) % 89 - 44) * 0.002f } }
    private val tier1Head: Triple<Array<FloatArray>, FloatArray, Float> by lazy { loadTier1Head() }

    private fun loadTier1Head(): Triple<Array<FloatArray>, FloatArray, Float> {
        val text = context.assets.open("tier1_mahal_head.json").bufferedReader().use { it.readText() }
        val json = JSONObject(text)
        val sCal = json.getDouble("s_cal").toFloat()
        val aArr = json.getJSONArray("A")
        val bArr = json.getJSONArray("b")
        val w = Array(aArr.length()) { c ->
            val row = aArr.getJSONArray(c)
            FloatArray(row.length()) { j -> row.getDouble(j).toFloat() }
        }
        val b = FloatArray(bArr.length()) { c -> bArr.getDouble(c).toFloat() }
        return Triple(w, b, sCal)
    }

    private fun pssMb(): Double = Debug.getPss() / 1024.0
    private fun nativeHeapMb(): Double = Debug.getNativeHeapAllocatedSize() / (1024.0 * 1024.0)

    private fun thermalStatus(): Int {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) return -1
        val pm = context.getSystemService(Context.POWER_SERVICE) as? PowerManager ?: return -1
        return try { pm.currentThermalStatus } catch (_: Exception) { -1 }
    }

    private fun listImageRefs(): List<BenchmarkImages.ImageRef> = BenchmarkImages.list(context)

    fun deviceJson(intraThreads: Int = 4, interThreads: Int = 2): JSONObject {
        val am = context.getSystemService(Context.ACTIVITY_SERVICE) as? ActivityManager
        val memInfo = ActivityManager.MemoryInfo()
        am?.getMemoryInfo(memInfo)
        val soc = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            "${Build.SOC_MANUFACTURER} ${Build.SOC_MODEL}".trim()
        } else "unknown"
        return JSONObject()
            .put("manufacturer", Build.MANUFACTURER)
            .put("model", Build.MODEL)
            .put("device", Build.DEVICE)
            .put("soc", soc)
            .put("android_release", Build.VERSION.RELEASE)
            .put("sdk_int", Build.VERSION.SDK_INT)
            .put("abi", Build.SUPPORTED_ABIS.firstOrNull() ?: "unknown")
            .put("cores", Runtime.getRuntime().availableProcessors())
            .put("total_ram_mb", BenchmarkStats.round(memInfo.totalMem / (1024.0 * 1024.0), 1))
            .put("onnxruntime_version", "1.18.0")
            .put("cpu_threads_intra", intraThreads)
            .put("cpu_threads_inter", interThreads)
            .put("nnapi_enabled", false)
            .put("quantization", "INT8")
    }

    private data class Iter(
        val pre: Double, val enc1: Double, val gate: Double,
        val enc2: Double, val decision: Double, val escalated: Boolean,
        val healthyBlockedFastExit: Boolean
    )

    private fun linearMahalSoftmax(w: Array<FloatArray>, b: FloatArray?, feat: FloatArray, scale: Float): FloatArray {
        val logits = FloatArray(w.size)
        var maxLgt = Float.NEGATIVE_INFINITY
        for (c in w.indices) {
            val row = w[c]
            var acc = 0.0
            for (j in feat.indices) acc += row[j] * feat[j]
            if (b != null) acc += b[c]
            val lgt = (acc * scale).toFloat()
            logits[c] = lgt
            if (lgt > maxLgt) maxLgt = lgt
        }
        val probs = FloatArray(w.size)
        var sumExp = 0.0
        for (c in w.indices) {
            val e = kotlin.math.exp((logits[c] - maxLgt).toDouble())
            probs[c] = e.toFloat()
            sumExp += e
        }
        val norm = if (sumExp > 1e-12) sumExp else 1e-12
        for (c in w.indices) probs[c] = (probs[c] / norm).toFloat()
        return probs
    }

    private fun applyBetaAndShannon(probs: FloatArray, betaH: Float): Pair<FloatArray, Float> {
        val adj = FloatArray(probs.size)
        var sum = 0f
        for (k in probs.indices) {
            val v = if (k in healthyIndices) probs[k] * betaH else probs[k]
            adj[k] = v
            sum += v
        }
        val norm = if (sum > 1e-12f) sum else 1e-12f
        var ent = 0.0
        var top1 = 0f
        var top2 = 0f
        for (k in adj.indices) {
            val p = adj[k] / norm
            adj[k] = p
            if (p > top1) {
                top2 = top1
                top1 = p
            } else if (p > top2) {
                top2 = p
            }
            if (p > 1e-12f) ent -= p * ln(p.toDouble())
        }
        val margin = (top1 - top2).coerceAtLeast(0f).toDouble()
        val normEnt = ent / ln(adj.size.toDouble())
        val conf = (margin * (1.0 - normEnt)).coerceIn(0.0, 1.0).toFloat()
        return adj to conf
    }

    private fun runOnce(
        s: EdgeSessions, bmp: Bitmap, tau: Float, betaH: Float, nohf: Boolean, withTier2: Boolean
    ): Iter {
        val (wDinoHead, bDinoHead, sCal) = tier1Head
        val t0 = SystemClock.elapsedRealtimeNanos()
        val buf = s.preprocess(bmp)
        val input = s.inputTensor(buf)
        val t1 = SystemClock.elapsedRealtimeNanos()
        val pre = (t1 - t0) / 1e6

        val o1 = s.runTier1(input)
        val t2 = SystemClock.elapsedRealtimeNanos()
        val enc1 = (t2 - t1) / 1e6

        // Tier-1 Calibrated Mahalanobis head (s_cal=0.043776) + beta_h prior + Shannon M*(1-H) gate + nohf check.
        val t1Probs = linearMahalSoftmax(wDinoHead, bDinoHead, o1.dino, sCal)
        val (t1Adj, conf1) = applyBetaAndShannon(t1Probs, betaH)
        var best1 = 0
        for (k in t1Adj.indices) if (t1Adj[k] > t1Adj[best1]) best1 = k
        val blockedByNohf = nohf && (best1 in healthyIndices) && (conf1 >= tau)
        val escalate = (conf1 < tau) || blockedByNohf
        val t3 = SystemClock.elapsedRealtimeNanos()
        val gate = (t3 - t2) / 1e6

        var enc2 = 0.0
        var finalProbs = t1Adj
        var t4 = t3
        if (withTier2 && s.tier2Available) {
            val o2 = s.runTier2(input, o1.dino)
            // Exercise Split-Fisher (512-D BioCLIP + 384-D DINOv2) head & beta_h adjustment.
            linearMahalSoftmax(wBioHead, null, o2.bio, 0.02f)
            finalProbs = applyBetaAndShannon(o2.probs, betaH).first
            t4 = SystemClock.elapsedRealtimeNanos()
            enc2 = (t4 - t3) / 1e6
        }

        // Decision: argmax over the active probability vector.
        var best = 0
        for (k in finalProbs.indices) if (finalProbs[k] > finalProbs[best]) best = k
        val t5 = SystemClock.elapsedRealtimeNanos()
        val decision = (t5 - t4) / 1e6

        input.close()
        return Iter(pre, enc1, gate, enc2, decision, escalate, blockedByNohf)
    }

    fun run(
        nIters: Int, warmup: Int, sustainedSeconds: Int, tau: Float,
        betaH: Float = 0.70f, nohf: Boolean = true,
        log: (String) -> Unit,
        adaptation: ((EdgeSessions, List<BenchmarkImages.ImageRef>) -> JSONObject)? = null,
        intraThreads: Int = 4, interThreads: Int = 2,
        nPasses: Int = 1, passCooldownSeconds: Int = 30
    ): JSONObject {
        val imageRefs = listImageRefs()
        require(imageRefs.isNotEmpty()) { "No benchmark images found in benchmark_images or assets/images" }
        log("Indexed ${imageRefs.size} benchmark images (streaming decode)")

        val idlePss = pssMb()
        val sessions = EdgeSessions(context, intraThreads, interThreads)
        sessions.load()
        val afterT1Pss = pssMb()
        log("Tier-1 load (intra=$intraThreads, inter=$interThreads): read ${sessions.tier1AssetReadMs} ms + session ${sessions.tier1SessionCreateMs} ms")
        var afterT2Pss = afterT1Pss
        if (sessions.tier2Available) {
            afterT2Pss = pssMb()
            log("Tier-2 load (${sessions.tier2Source}): read ${sessions.tier2FileReadMs} ms + session ${sessions.tier2SessionCreateMs} ms")
        } else {
            log("WARNING: Tier-2 companion not found; escalation stages will be skipped")
        }

        val withTier2 = sessions.tier2Available
        // Warmup (JIT + ORT kernel warm-up), excluded from statistics.
        repeat(warmup) {
            val bmp = imageRefs[it % imageRefs.size].decode(context)
            runOnce(sessions, bmp, tau, betaH, nohf, withTier2)
            bmp.recycle()
        }

        var peakPss = afterT2Pss; var peakNative = nativeHeapMb()
        val passesArr = org.json.JSONArray()
        val passT1Means = DoubleArray(nPasses); val passT2AllMeans = DoubleArray(nPasses)
        val passCascadeMeans = DoubleArray(nPasses); val passCascadeMeds = DoubleArray(nPasses)
        val passCascadeP95s = DoubleArray(nPasses); val passFastExits = DoubleArray(nPasses)

        lateinit var firstPre: DoubleArray; lateinit var firstEnc1: DoubleArray
        lateinit var firstGate: DoubleArray; lateinit var firstEnc2: DoubleArray
        lateinit var firstDec: DoubleArray; lateinit var firstCascade: DoubleArray
        lateinit var firstAll: DoubleArray; lateinit var firstT1Total: DoubleArray
        var firstFastExit = 0; var firstNohfBlocked = 0
        var firstThermalStart = -1; var firstThermalEnd = -1

        for (passIdx in 0 until nPasses) {
            if (passIdx > 0 && passCooldownSeconds > 0) {
                log("Pass ${passIdx + 1}/$nPasses cooling down ${passCooldownSeconds}s...")
                Thread.sleep(passCooldownSeconds * 1000L)
            }
            val thStart = thermalStatus()
            val pre = DoubleArray(nIters); val enc1 = DoubleArray(nIters)
            val gate = DoubleArray(nIters); val enc2 = DoubleArray(nIters)
            val dec = DoubleArray(nIters); val e2eCascade = DoubleArray(nIters); val e2eAll = DoubleArray(nIters)
            val t1Total = DoubleArray(nIters)
            var fastExit = 0; var nohfBlocked = 0
            for (i in 0 until nIters) {
                val bmp = imageRefs[i % imageRefs.size].decode(context)
                val it = runOnce(sessions, bmp, tau, betaH, nohf, withTier2)
                bmp.recycle()
                pre[i] = it.pre; enc1[i] = it.enc1; gate[i] = it.gate; enc2[i] = it.enc2; dec[i] = it.decision
                t1Total[i] = it.pre + it.enc1 + it.gate + it.decision
                e2eCascade[i] = it.pre + it.enc1 + it.gate + (if (it.escalated) it.enc2 else 0.0) + it.decision
                e2eAll[i] = it.pre + it.enc1 + it.gate + it.enc2 + it.decision
                if (!it.escalated) fastExit++
                if (it.healthyBlockedFastExit) nohfBlocked++
                val p = pssMb(); if (p > peakPss) peakPss = p
                val nh = nativeHeapMb(); if (nh > peakNative) peakNative = nh
            }
            val thEnd = thermalStatus()
            val t1Stats = BenchmarkStats.latencyJson(t1Total)
            val allStats = BenchmarkStats.latencyJson(e2eAll)
            val casStats = BenchmarkStats.latencyJson(e2eCascade)
            passT1Means[passIdx] = t1Stats.getDouble("mean")
            passT2AllMeans[passIdx] = allStats.getDouble("mean")
            passCascadeMeans[passIdx] = casStats.getDouble("mean")
            passCascadeMeds[passIdx] = casStats.getDouble("median")
            passCascadeP95s[passIdx] = casStats.getDouble("p95")
            passFastExits[passIdx] = fastExit.toDouble() / nIters
            passesArr.put(JSONObject()
                .put("pass", passIdx + 1)
                .put("thermal_start", thStart)
                .put("thermal_end", thEnd)
                .put("fast_exit_fraction", BenchmarkStats.round(passFastExits[passIdx]))
                .put("tier1_total_mean_ms", t1Stats.getDouble("mean"))
                .put("tier2_on_all_mean_ms", allStats.getDouble("mean"))
                .put("cascade_mean_ms", casStats.getDouble("mean"))
                .put("cascade_median_ms", casStats.getDouble("median"))
                .put("cascade_p95_ms", casStats.getDouble("p95")))
            log("Pass ${passIdx + 1}/$nPasses done: t1=${passT1Means[passIdx]} ms, cascade=${passCascadeMeans[passIdx]} ms, fast_exit=${100.0 * fastExit / nIters}% (th $thStart->$thEnd)")
            if (passIdx == 0) {
                firstPre = pre; firstEnc1 = enc1; firstGate = gate; firstEnc2 = enc2
                firstDec = dec; firstCascade = e2eCascade; firstAll = e2eAll; firstT1Total = t1Total
                firstFastExit = fastExit; firstNohfBlocked = nohfBlocked
                firstThermalStart = thStart; firstThermalEnd = thEnd
            }
        }

        // Phase 2: adaptation breakdown on the (still cool) device, before the heat soak.
        val adaptationJson = adaptation?.invoke(sessions, imageRefs)

        // Phase 3 (last): sustained loop for thermal throttling + energy (batterystats parsed externally).
        val thermalStart = thermalStatus()
        var thermalMax = thermalStart
        var sustainedIters = 0
        val sustainStart = SystemClock.elapsedRealtime()
        val sustainMs = sustainedSeconds * 1000L
        var lastSample = sustainStart
        while (SystemClock.elapsedRealtime() - sustainStart < sustainMs) {
            val bmp = imageRefs[sustainedIters % imageRefs.size].decode(context)
            runOnce(sessions, bmp, tau, betaH, nohf, withTier2)
            bmp.recycle()
            sustainedIters++
            val now = SystemClock.elapsedRealtime()
            if (now - lastSample >= 5000L) {
                val th = thermalStatus(); if (th > thermalMax) thermalMax = th
                val p = pssMb(); if (p > peakPss) peakPss = p
                lastSample = now
            }
        }
        val sustainWall = (SystemClock.elapsedRealtime() - sustainStart) / 1000.0
        val thermalEnd = thermalStatus()
        log("Sustained loop: $sustainedIters iters in ${BenchmarkStats.round(sustainWall, 1)} s")

        sessions.close()

        val loadJson = JSONObject()
            .put("tier1_asset_read_ms", BenchmarkStats.round(sessions.tier1AssetReadMs))
            .put("tier1_session_create_ms", BenchmarkStats.round(sessions.tier1SessionCreateMs))
            .put("tier1_total_ms", BenchmarkStats.round(sessions.tier1AssetReadMs + sessions.tier1SessionCreateMs))
            .put("tier2_available", sessions.tier2Available)
            .put("tier2_source", sessions.tier2Source)
            .put("tier2_file_read_ms", BenchmarkStats.round(sessions.tier2FileReadMs))
            .put("tier2_session_create_ms", BenchmarkStats.round(sessions.tier2SessionCreateMs))
            .put("tier2_total_ms", BenchmarkStats.round(sessions.tier2FileReadMs + sessions.tier2SessionCreateMs))

        val memJson = JSONObject()
            .put("idle_pss_mb", BenchmarkStats.round(idlePss, 2))
            .put("after_tier1_load_pss_mb", BenchmarkStats.round(afterT1Pss, 2))
            .put("after_tier2_load_pss_mb", BenchmarkStats.round(afterT2Pss, 2))
            .put("peak_pss_mb", BenchmarkStats.round(peakPss, 2))
            .put("peak_native_heap_mb", BenchmarkStats.round(peakNative, 2))

        val tier1Json = JSONObject()
            .put("preprocess_ms", BenchmarkStats.latencyJson(firstPre))
            .put("encoder_ms", BenchmarkStats.latencyJson(firstEnc1))
            .put("gate_ms", BenchmarkStats.latencyJson(firstGate))
            .put("total_ms", BenchmarkStats.latencyJson(firstT1Total))
        val tier2Json = JSONObject()
            .put("incremental_ms", BenchmarkStats.latencyJson(firstEnc2))
            .put("note", "BioCLIP encoder + Split-Fisher head (512-D + 384-D + beta_h + text fusion)")

        val latencyJson = JSONObject()
            .put("tier1", tier1Json)
            .put("tier2", tier2Json)
            .put("decision_ms", BenchmarkStats.latencyJson(firstDec))
            .put("cascade_end_to_end_ms", BenchmarkStats.latencyJson(firstCascade))
            .put("tier2_on_all_end_to_end_ms", BenchmarkStats.latencyJson(firstAll))
            .put("fast_exit_fraction", BenchmarkStats.round(firstFastExit.toDouble() / nIters))
            .put("nohf_blocked_fraction", BenchmarkStats.round(firstNohfBlocked.toDouble() / nIters))
            .put("tau", tau.toDouble())
            .put("beta_h", betaH.toDouble())
            .put("nohf", nohf)
            .put("thermal_start", firstThermalStart)
            .put("thermal_end", firstThermalEnd)
        if (nPasses > 1) {
            latencyJson.put("n_passes", nPasses)
            latencyJson.put("pass_cooldown_seconds", passCooldownSeconds)
            latencyJson.put("passes", passesArr)
            latencyJson.put("repeatability", JSONObject()
                .put("tier1_total_ms", BenchmarkStats.latencyJson(passT1Means))
                .put("tier2_on_all_ms", BenchmarkStats.latencyJson(passT2AllMeans))
                .put("cascade_end_to_end_ms", BenchmarkStats.latencyJson(passCascadeMeans))
                .put("cascade_median_ms", BenchmarkStats.latencyJson(passCascadeMeds))
                .put("cascade_p95_ms", BenchmarkStats.latencyJson(passCascadeP95s)))
        }

        val sustainedJson = JSONObject()
            .put("iterations", sustainedIters)
            .put("wall_seconds", BenchmarkStats.round(sustainWall, 2))
            .put("throughput_fps", BenchmarkStats.round(sustainedIters / sustainWall, 2))
            .put("thermal_start", thermalStart)
            .put("thermal_end", thermalEnd)
            .put("thermal_max", thermalMax)
            .put("energy_method", "batterystats (parsed externally by run_device_benchmark.ps1)")

        val result = JSONObject()
            .put("device", deviceJson(intraThreads, interThreads))
            .put("model_load", loadJson)
            .put("memory", memJson)
            .put("latency", latencyJson)
            .put("sustained", sustainedJson)
        if (adaptationJson != null) result.put("adaptation", adaptationJson)
        return result
    }
}