package com.biodino.edge.data.engine

import com.biodino.edge.domain.model.CustomEnrolledDisease
import com.biodino.edge.domain.model.DiagnosisResult
import com.biodino.edge.data.repository.PathologyCatalog
import kotlin.math.exp
import kotlin.math.ln
import kotlin.math.max
import kotlin.math.min

object InferenceMath {

    fun fuseCustomPrototypes(
        baseProbabilities: FloatArray,
        baseConfidence: Float,
        queryFeatures: FloatArray,
        customPrototypes: List<CustomEnrolledDisease>,
        foliageScore: Float,
        isDark: Boolean,
        latencyMs: Float,
        mahalanobisHead: MahalanobisHead? = null
    ): DiagnosisResult {
        val baseClassesCount = baseProbabilities.size
        val totalClasses = baseClassesCount + customPrototypes.size

        if (mahalanobisHead != null && mahalanobisHead.weights.size == totalClasses) {
            return scoreMahalanobisHead(
                head = mahalanobisHead,
                queryFeatures = queryFeatures,
                baseClassesCount = baseClassesCount,
                customPrototypes = customPrototypes,
                foliageScore = foliageScore,
                isDark = isDark,
                latencyMs = latencyMs
            )
        }

        // Legacy fallback if no MahalanobisHead is available
        val combinedLogits = FloatArray(totalClasses)
        for (i in 0 until baseClassesCount) {
            combinedLogits[i] = ln(max(baseProbabilities[i], 1e-12f))
        }
        var maxCustomDot = 0f
        for (j in customPrototypes.indices) {
            val proto = customPrototypes[j].prototypeEmbedding
            val dim = minOf(queryFeatures.size, proto.size)
            var dot = 0f
            for (k in 0 until dim) dot += queryFeatures[k] * proto[k]
            if (dot > maxCustomDot) maxCustomDot = dot
            combinedLogits[baseClassesCount + j] = 22.0f * (dot - 0.68f)
        }
        return finalizeDecision(
            logits = combinedLogits,
            healthyFlags = null,
            effectiveFoliageScore = max(foliageScore, maxCustomDot),
            isDark = isDark,
            baseClassesCount = baseClassesCount,
            customPrototypes = customPrototypes,
            latencyMs = latencyMs,
            legacyBaseConf = baseConfidence,
            legacyFoliageScore = foliageScore,
            legacyMaxCustomDot = maxCustomDot
        )
    }

    private fun scoreMahalanobisHead(
        head: MahalanobisHead,
        queryFeatures: FloatArray,
        baseClassesCount: Int,
        customPrototypes: List<CustomEnrolledDisease>,
        foliageScore: Float,
        isDark: Boolean,
        latencyMs: Float
    ): DiagnosisResult {
        val totalClasses = head.weights.size
        val logits = FloatArray(totalClasses)
        var maxCentroidDot = -1.0f

        for (c in 0 until totalClasses) {
            val w = head.weights[c]
            val centroid = head.classCentroids[c]
            val dim = minOf(queryFeatures.size, w.size)
            var acc = 0.0
            var dot = 0.0f
            for (k in 0 until dim) {
                val qk = queryFeatures[k]
                acc += w[k].toDouble() * qk.toDouble()
                dot += centroid[k] * qk
            }
            logits[c] = (head.sCal.toDouble() * (acc + head.biases[c].toDouble())).toFloat()
            if (dot > maxCentroidDot) maxCentroidDot = dot
        }

        val effectiveFoliage = max(foliageScore, maxCentroidDot)
        return finalizeDecision(
            logits = logits,
            healthyFlags = head.healthyFlags,
            effectiveFoliageScore = effectiveFoliage,
            isDark = isDark,
            baseClassesCount = baseClassesCount,
            customPrototypes = customPrototypes,
            latencyMs = latencyMs
        )
    }

    private fun finalizeDecision(
        logits: FloatArray,
        healthyFlags: BooleanArray?,
        effectiveFoliageScore: Float,
        isDark: Boolean,
        baseClassesCount: Int,
        customPrototypes: List<CustomEnrolledDisease>,
        latencyMs: Float,
        legacyBaseConf: Float? = null,
        legacyFoliageScore: Float = 1.0f,
        legacyMaxCustomDot: Float = 0f
    ): DiagnosisResult {
        val totalClasses = logits.size
        var maxLogit = Float.NEGATIVE_INFINITY
        for (l in logits) if (l > maxLogit) maxLogit = l

        var sumExp = 0.0
        val rawProbs = DoubleArray(totalClasses)
        for (i in 0 until totalClasses) {
            val e = exp((logits[i] - maxLogit).toDouble())
            rawProbs[i] = e
            sumExp += e
        }
        val combinedProbs = FloatArray(totalClasses)
        var weightedSum = 0.0
        for (i in 0 until totalClasses) {
            var p = rawProbs[i] / sumExp
            if (healthyFlags != null && healthyFlags[i]) {
                p *= MahalanobisSolver.BETA_H_DEFAULT.toDouble()
            }
            combinedProbs[i] = p.toFloat()
            weightedSum += p
        }
        val norm = if (weightedSum > 1e-12) weightedSum else 1e-12
        for (i in 0 until totalClasses) {
            combinedProbs[i] = (combinedProbs[i] / norm).toFloat()
        }

        var top1 = 0f
        var topIdx = 0
        for (i in 0 until totalClasses) {
            val p = combinedProbs[i]
            if (p > top1) {
                top1 = p
                topIdx = i
            }
        }

        var activeConfidence = computeShannonConfidence(combinedProbs, effectiveFoliageScore, isDark)

        if (legacyBaseConf != null) {
            if (topIdx < baseClassesCount) {
                if (legacyFoliageScore < 0.28f || legacyBaseConf < 0.20f) {
                    activeConfidence = min(activeConfidence, legacyBaseConf)
                }
            } else if (legacyMaxCustomDot < 0.65f) {
                activeConfidence = activeConfidence.coerceAtMost(0.12f)
            }
        }

        val selectedDisease = if (topIdx < baseClassesCount) {
            PathologyCatalog.NOVEL_DISEASES.getOrElse(topIdx) { PathologyCatalog.NOVEL_DISEASES[0] }
        } else {
            customPrototypes[topIdx - baseClassesCount].toDiseaseInfo(topIdx)
        }

        return DiagnosisResult(
            diseaseInfo = selectedDisease,
            probability = top1,
            confidence = activeConfidence,
            latencyMs = latencyMs,
            allProbabilities = combinedProbs,
            foliageScore = effectiveFoliageScore,
            isFoliage = effectiveFoliageScore >= 0.12f && !isDark,
            isTooDark = isDark
        )
    }

    /**
     * Computes Shannon margin-entropy confidence M * (1 - H_norm) weighted by the
     * soft foliage gate [(foliageScore - 0.35) / 0.20]_0^1, matching BioDINOEdgeMobile.
     */
    fun computeShannonConfidence(
        probs: FloatArray,
        foliageScore: Float,
        isDark: Boolean
    ): Float {
        if (isDark || foliageScore < 0.12f || probs.isEmpty()) return 0.0f
        var top1 = 0f
        var top2 = 0f
        var entropy = 0.0
        for (p in probs) {
            if (p > top1) {
                top2 = top1
                top1 = p
            } else if (p > top2) {
                top2 = p
            }
            if (p > 1e-12f) entropy -= p * ln(p.toDouble())
        }
        val margin = max(0f, top1 - top2)
        val lnK = if (probs.size > 1) ln(probs.size.toDouble()) else 1.0
        val normEntropy = (entropy / lnK).toFloat()
        val rawConf = margin * max(0f, 1.0f - normEntropy)
        val foliageGate = min(1.0f, max(0.0f, (foliageScore - 0.35f) / 0.20f))
        return rawConf * foliageGate
    }
}
