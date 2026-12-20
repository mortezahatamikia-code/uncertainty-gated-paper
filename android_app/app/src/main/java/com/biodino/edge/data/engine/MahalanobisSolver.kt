package com.biodino.edge.data.engine

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import android.graphics.Matrix
import android.graphics.Paint
import com.biodino.edge.data.image.BitmapUtils
import com.biodino.edge.domain.model.CustomEnrolledDisease
import org.ejml.data.DMatrixRMaj
import org.ejml.dense.row.factory.DecompositionFactory_DDRM
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.ln
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sqrt

data class BaseSupportStats(
    val numClasses: Int,
    val dim: Int,
    val nSamples: Int,
    val sCal: Double,
    val counts: IntArray,
    val healthyFlags: BooleanArray,
    val means: Array<DoubleArray>,
    val rtr: DoubleArray,
    val sumNorm4: Double
)

data class MahalanobisHead(
    val weights: Array<FloatArray>,
    val biases: FloatArray,
    val sCal: Float,
    val healthyFlags: BooleanArray,
    val classCentroids: Array<FloatArray>
)

/**
 * Shared closed-form Ledoit-Wolf shrinkage and dense Cholesky Mahalanobis solver
 * matching pipeline/core_math.fit_mahalanobis. Used by both main enrollment and benchmark.
 */
object MahalanobisSolver {

    const val S_CAL_DEFAULT = 1.0 / 22.843758816231386
    const val BETA_H_DEFAULT = 0.70f
    const val N_VIEWS = 8

    fun loadBaseSupportStats(stream: InputStream): BaseSupportStats {
        val bytes = stream.readBytes()
        val buf = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        val numClasses = buf.int
        val dim = buf.int
        val nSamples = buf.int
        val sCal = buf.double
        val sumNorm4 = buf.double

        val counts = IntArray(numClasses) { buf.int }
        val healthyFlags = BooleanArray(numClasses) { buf.get().toInt() != 0 }
        val means = Array(numClasses) { DoubleArray(dim) { buf.double } }

        val rtr = DoubleArray(dim * dim)
        for (i in 0 until dim) {
            for (j in i until dim) {
                val v = buf.double
                rtr[i * dim + j] = v
                rtr[j * dim + i] = v
            }
        }
        return BaseSupportStats(numClasses, dim, nSamples, sCal, counts, healthyFlags, means, rtr, sumNorm4)
    }

    /**
     * Closed-form analytical Ledoit-Wolf shrinkage intensity on centered scatter RTR = R^T R.
     */
    fun ledoitWolfShrinkage(
        scatterRtr: DoubleArray,
        sumNorm4: Double,
        n: Int,
        d: Int
    ): Double {
        if (n < 2 || d <= 0) return 1.0
        var trRtr = 0.0
        var froRtr2 = 0.0
        for (i in 0 until d) {
            val rowOff = i * d
            trRtr += scatterRtr[rowOff + i]
            for (j in 0 until d) {
                val v = scatterRtr[rowOff + j]
                froRtr2 += v * v
            }
        }
        val nD = n.toDouble()
        val trS = trRtr / nD
        val trS2 = froRtr2 / (nD * nD)
        val denom = (nD * nD) * (trS2 - (trS * trS) / d.toDouble())
        if (denom <= 1e-18) return 1.0
        val num = sumNorm4 - nD * trS2
        return (num / denom).coerceIn(0.0, 1.0)
    }

    /**
     * Cholesky factorization Sigma = L L^T using EJML dense double decomposition.
     */
    fun choleskyLower(sigma: DMatrixRMaj): DMatrixRMaj {
        val d = sigma.numRows
        val chol = DecompositionFactory_DDRM.chol(d, true)
        if (!chol.decompose(sigma)) {
            throw IllegalStateException("Cholesky failed: shrunk covariance not positive definite")
        }
        return chol.getT(null)
    }

    /**
     * Triangular forward/back solve L z = rhs[c], L^T w = z -> w = Sigma^{-1} rhs[c],
     * with bias[c] = -0.5 * dot(means[c], w) + ln(priors[c]).
     */
    fun solveTriangularWeights(
        l: DMatrixRMaj,
        means: Array<DoubleArray>,
        rhs: Array<DoubleArray>,
        priors: DoubleArray
    ): Pair<Array<DoubleArray>, DoubleArray> {
        val nClasses = means.size
        val d = means[0].size
        val w = Array(nClasses) { DoubleArray(d) }
        val bias = DoubleArray(nClasses)
        val z = DoubleArray(d)
        val y = DoubleArray(d)

        for (c in 0 until nClasses) {
            val rc = rhs[c]
            val mc = means[c]
            for (i in 0 until d) {
                var acc = rc[i]
                for (j in 0 until i) acc -= l.get(i, j) * z[j]
                z[i] = acc / l.get(i, i)
            }
            for (i in d - 1 downTo 0) {
                var acc = z[i]
                for (j in i + 1 until d) acc -= l.get(j, i) * y[j]
                y[i] = acc / l.get(i, i)
            }
            var dot = 0.0
            for (j in 0 until d) {
                w[c][j] = y[j]
                dot += mc[j] * y[j]
            }
            bias[c] = -0.5 * dot + ln(max(priors[c], 1e-300))
        }
        return w to bias
    }

    /**
     * Exact incremental Ledoit-Wolf + Cholesky fit matching core_math.fit_mahalanobis
     * over (base classes + user-enrolled 8-view custom classes) with uniform priors.
     */
    fun fitIncremental(
        base: BaseSupportStats,
        customClasses: List<CustomEnrolledDisease>
    ): MahalanobisHead {
        val d = base.dim
        val baseC = base.numClasses
        val totalC = baseC + customClasses.size

        val rtr = base.rtr.copyOf()
        var sumNorm4 = base.sumNorm4
        var nTotal = base.nSamples

        val meansAll = Array(totalC) { c ->
            if (c < baseC) base.means[c].copyOf() else DoubleArray(d)
        }
        val healthyFlags = BooleanArray(totalC) { c ->
            if (c < baseC) base.healthyFlags[c] else customClasses[c - baseC].isHealthy
        }

        for (m in customClasses.indices) {
            val item = customClasses[m]
            val flat = if (item.supportEmbeddings.size >= d) item.supportEmbeddings else item.prototypeEmbedding
            val kSamples = flat.size / d
            if (kSamples <= 0) continue

            val mean = meansAll[baseC + m]
            for (s in 0 until kSamples) {
                val off = s * d
                for (j in 0 until d) mean[j] += flat[off + j].toDouble()
            }
            for (j in 0 until d) mean[j] /= kSamples.toDouble()

            val res = DoubleArray(d)
            for (s in 0 until kSamples) {
                val off = s * d
                var norm2 = 0.0
                for (j in 0 until d) {
                    val r = flat[off + j].toDouble() - mean[j]
                    res[j] = r
                    norm2 += r * r
                }
                sumNorm4 += norm2 * norm2
                for (i in 0 until d) {
                    val ri = res[i]
                    val rowOff = i * d
                    for (j in i until d) {
                        rtr[rowOff + j] += ri * res[j]
                    }
                }
            }
            nTotal += kSamples
        }

        // Mirror upper triangle back to lower after custom updates
        for (i in 0 until d) {
            val rowOff = i * d
            for (j in 0 until i) {
                rtr[rowOff + j] = rtr[j * d + i]
            }
        }

        val df = max(nTotal - totalC, 1).toDouble()
        val rho = ledoitWolfShrinkage(rtr, sumNorm4, nTotal, d)
        var traceRtr = 0.0
        for (i in 0 until d) traceRtr += rtr[i * d + i]
        val nu = max((traceRtr / df) / d.toDouble(), 1e-12)

        val sigma = DMatrixRMaj(d, d)
        val oneMinusRho = 1.0 - rho
        for (i in 0 until d) {
            val rowOff = i * d
            for (j in 0 until d) {
                val cov = oneMinusRho * (rtr[rowOff + j] / df) + if (i == j) rho * nu else 0.0
                sigma.set(i, j, cov)
            }
        }

        val l = choleskyLower(sigma)
        val priors = DoubleArray(totalC) { 1.0 / totalC.toDouble() }
        val (wDouble, bDouble) = solveTriangularWeights(l, meansAll, meansAll, priors)

        val weights = Array(totalC) { c -> FloatArray(d) { j -> wDouble[c][j].toFloat() } }
        val biases = FloatArray(totalC) { c -> bDouble[c].toFloat() }
        val centroids = Array(totalC) { c ->
            var normSq = 0.0
            val mc = meansAll[c]
            for (j in 0 until d) normSq += mc[j] * mc[j]
            val invNorm = if (normSq > 1e-24) 1.0 / sqrt(normSq) else 0.0
            FloatArray(d) { j -> (mc[j] * invNorm).toFloat() }
        }

        return MahalanobisHead(
            weights = weights,
            biases = biases,
            sCal = base.sCal.toFloat(),
            healthyFlags = healthyFlags,
            classCentroids = centroids
        )
    }

    /**
     * Generates N_VIEWS (1 canonical + 7 geometrically & photometrically augmented) 224x224 views
     * matching pipeline/data_engine.build_augmentation_pipeline for on-device few-shot calibration.
     */
    fun extractEightViewEmbeddings(
        bitmaps: List<Bitmap>,
        extractor: (Bitmap) -> FloatArray
    ): FloatArray {
        val embeddings = ArrayList<FloatArray>(bitmaps.size * N_VIEWS)
        val paint = Paint(Paint.FILTER_BITMAP_FLAG)

        for (rawBmp in bitmaps) {
            val safeBmp = if (rawBmp.config == Bitmap.Config.HARDWARE) {
                rawBmp.copy(Bitmap.Config.ARGB_8888, false) ?: rawBmp
            } else {
                rawBmp
            }
            val square = BitmapUtils.centerCropToSquare(safeBmp)
            val canonical = if (square.width == 224 && square.height == 224) {
                square
            } else {
                Bitmap.createScaledBitmap(square, 224, 224, true)
            }

            embeddings.add(extractor(canonical))

            for (v in 1 until N_VIEWS) {
                val flipH = if (v % 2 == 0) -1f else 1f
                val flipV = if (v % 4 < 2) -1f else 1f
                val angle = ((v % 8) - 4) * 3.75f
                val brightness = 1f + ((v % 3) - 1) * 0.2f

                val m = Matrix().apply {
                    postScale(flipH, flipV, 112f, 112f)
                    postRotate(angle, 112f, 112f)
                }
                val rotated = Bitmap.createBitmap(canonical, 0, 0, 224, 224, m, true)
                val aug = Bitmap.createBitmap(rotated.width, rotated.height, Bitmap.Config.ARGB_8888)
                val cm = ColorMatrix(floatArrayOf(
                    brightness, 0f, 0f, 0f, 0f,
                    0f, brightness, 0f, 0f, 0f,
                    0f, 0f, brightness, 0f, 0f,
                    0f, 0f, 0f, 1f, 0f
                ))
                paint.colorFilter = ColorMatrixColorFilter(cm)
                Canvas(aug).drawBitmap(rotated, 0f, 0f, paint)
                if (rotated != canonical) rotated.recycle()

                embeddings.add(extractor(aug))
                aug.recycle()
            }

            if (canonical != square && canonical != rawBmp) canonical.recycle()
            if (square != safeBmp && square != rawBmp) square.recycle()
            if (safeBmp != rawBmp) safeBmp.recycle()
        }

        val dim = embeddings.firstOrNull()?.size ?: 384
        val flat = FloatArray(embeddings.size * dim)
        for (i in embeddings.indices) {
            System.arraycopy(embeddings[i], 0, flat, i * dim, min(dim, embeddings[i].size))
        }
        return flat
    }

    fun centroidFromFlat(flat: FloatArray, dim: Int = 384): FloatArray {
        val count = if (dim > 0) flat.size / dim else 0
        if (count == 0) return FloatArray(dim)
        val sum = DoubleArray(dim)
        for (s in 0 until count) {
            val off = s * dim
            for (j in 0 until dim) sum[j] += flat[off + j].toDouble()
        }
        var normSq = 0.0
        for (j in 0 until dim) {
            sum[j] /= count.toDouble()
            normSq += sum[j] * sum[j]
        }
        val invNorm = if (normSq > 1e-24) 1.0 / sqrt(normSq) else 0.0
        return FloatArray(dim) { j -> (sum[j] * invNorm).toFloat() }
    }
}
