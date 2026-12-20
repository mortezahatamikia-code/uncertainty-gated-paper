package com.biodino.edge.data.engine

import com.biodino.edge.domain.model.CustomEnrolledDisease
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs
import kotlin.math.sqrt

class MahalanobisSolverTest {

    @Test
    fun incrementalFitMatchesFullJointSolve() {
        val rng = java.util.Random(42)
        val dim = 16
        val baseC = 3
        val customC = 1
        val totalC = baseC + customC
        val perClass = 12

        val allSamples = Array(totalC * perClass) { i ->
            val c = i / perClass
            DoubleArray(dim) { d ->
                val signal = if (d == c * 2) 2.5 else 0.0
                val v = signal + 0.15 * rng.nextGaussian()
                v
            }.let { arr ->
                val norm = sqrt(arr.sumOf { it * it })
                DoubleArray(dim) { d -> arr[d] / norm }
            }
        }
        val labels = IntArray(totalC * perClass) { it / perClass }

        // Build BaseSupportStats for first 3 classes
        val nBase = baseC * perClass
        val baseCounts = IntArray(baseC) { perClass }
        val baseMeans = Array(baseC) { c ->
            DoubleArray(dim) { d ->
                (0 until perClass).sumOf { k -> allSamples[c * perClass + k][d] } / perClass
            }
        }
        val baseRtr = DoubleArray(dim * dim)
        var baseSumNorm4 = 0.0
        for (i in 0 until nBase) {
            val c = labels[i]
            var n2 = 0.0
            val res = DoubleArray(dim) { d ->
                val r = allSamples[i][d] - baseMeans[c][d]
                n2 += r * r
                r
            }
            baseSumNorm4 += n2 * n2
            for (r in 0 until dim) {
                for (col in 0 until dim) {
                    baseRtr[r * dim + col] += res[r] * res[col]
                }
            }
        }
        val baseStats = BaseSupportStats(
            numClasses = baseC,
            dim = dim,
            nSamples = nBase,
            sCal = MahalanobisSolver.S_CAL_DEFAULT,
            counts = baseCounts,
            healthyFlags = booleanArrayOf(false, false, true),
            means = baseMeans,
            rtr = baseRtr,
            sumNorm4 = baseSumNorm4
        )

        val customSupportFlat = FloatArray(perClass * dim)
        for (k in 0 until perClass) {
            val sample = allSamples[baseC * perClass + k]
            for (d in 0 until dim) customSupportFlat[k * dim + d] = sample[d].toFloat()
        }
        val custom = CustomEnrolledDisease(
            id = "c1",
            commonName = "Custom Leaf Rust",
            hostPlant = "Tomato",
            latinTaxonomy = "Puccinia",
            isHealthy = false,
            primarySymptom = "Rust pustules",
            actionableAdvice = "Copper spray",
            prototypeEmbedding = MahalanobisSolver.centroidFromFlat(customSupportFlat, dim),
            supportEmbeddings = customSupportFlat,
            shotCount = 2
        )

        val incHead = MahalanobisSolver.fitIncremental(baseStats, listOf(custom))

        // Full stats baseline (treating all 4 classes as base)
        val fullMeans = Array(totalC) { c ->
            DoubleArray(dim) { d ->
                (0 until perClass).sumOf { k -> allSamples[c * perClass + k][d] } / perClass
            }
        }
        val fullRtr = DoubleArray(dim * dim)
        var fullSumNorm4 = 0.0
        for (i in 0 until totalC * perClass) {
            val c = labels[i]
            var n2 = 0.0
            val res = DoubleArray(dim) { d ->
                val r = allSamples[i][d] - fullMeans[c][d]
                n2 += r * r
                r
            }
            fullSumNorm4 += n2 * n2
            for (r in 0 until dim) {
                for (col in 0 until dim) {
                    fullRtr[r * dim + col] += res[r] * res[col]
                }
            }
        }
        val fullStats = BaseSupportStats(
            numClasses = totalC,
            dim = dim,
            nSamples = totalC * perClass,
            sCal = MahalanobisSolver.S_CAL_DEFAULT,
            counts = IntArray(totalC) { perClass },
            healthyFlags = booleanArrayOf(false, false, true, false),
            means = fullMeans,
            rtr = fullRtr,
            sumNorm4 = fullSumNorm4
        )
        val fullHead = MahalanobisSolver.fitIncremental(fullStats, emptyList())

        assertEquals(totalC, incHead.weights.size)
        for (c in 0 until totalC) {
            assertEquals(fullHead.biases[c], incHead.biases[c], 1e-2f)
            for (d in 0 until dim) {
                assertEquals(fullHead.weights[c][d], incHead.weights[c][d], 1e-2f)
            }
        }

        // Verify query prediction for custom class sample
        val query = FloatArray(dim) { d -> allSamples[baseC * perClass][d].toFloat() }
        val res = InferenceMath.fuseCustomPrototypes(
            baseProbabilities = floatArrayOf(0.4f, 0.3f, 0.3f),
            baseConfidence = 0.1f,
            queryFeatures = query,
            customPrototypes = listOf(custom),
            foliageScore = 0.8f,
            isDark = false,
            latencyMs = 5f,
            mahalanobisHead = incHead
        )
        assertEquals(custom.commonName, res.diseaseInfo.commonName)
        assertTrue(res.confidence > 0.5f)
        assertTrue(abs(res.allProbabilities.sum() - 1.0f) < 1e-4f)
    }
}
