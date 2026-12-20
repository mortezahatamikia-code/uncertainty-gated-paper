package com.biodino.edge.domain.repository

import com.biodino.edge.data.engine.MahalanobisHead
import com.biodino.edge.domain.model.CustomEnrolledDisease
import kotlinx.coroutines.flow.StateFlow

/**
 * Domain contract for persisting and observing custom enrolled prototype classes
 * along with their fitted Mahalanobis classification head.
 */
interface ICustomPrototypesRepository {
    val customPrototypes: StateFlow<List<CustomEnrolledDisease>>
    val mahalanobisHead: StateFlow<MahalanobisHead?>

    fun enrollNewDisease(
        commonName: String,
        hostPlant: String,
        latinName: String,
        isHealthy: Boolean,
        symptom: String,
        advice: String,
        calibratedPrototype: FloatArray,
        supportEmbeddings: FloatArray = FloatArray(0),
        shotCount: Int = 5
    ): CustomEnrolledDisease

    fun deleteCustomDisease(id: String)
    fun clearAll()
}
