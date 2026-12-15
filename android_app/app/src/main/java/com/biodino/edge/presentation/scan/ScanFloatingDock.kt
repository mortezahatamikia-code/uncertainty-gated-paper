package com.biodino.edge.presentation.scan

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AddCircle
import androidx.compose.material.icons.filled.BatteryChargingFull
import androidx.compose.material.icons.filled.BatterySaver
import androidx.compose.material.icons.filled.Calculate
import androidx.compose.material.icons.filled.CameraAlt
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.CloudDownload
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.LocalFlorist
import androidx.compose.material.icons.filled.PauseCircle
import androidx.compose.material.icons.filled.PhotoLibrary
import androidx.compose.material.icons.filled.PlayCircle
import androidx.compose.material.icons.filled.Tune
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.biodino.edge.data.locale.AppStrings
import com.biodino.edge.presentation.theme.AlertAmber
import com.biodino.edge.presentation.theme.BorderHighlight
import com.biodino.edge.presentation.theme.EmeraldAccent
import com.biodino.edge.presentation.theme.EmeraldNeon
import com.biodino.edge.presentation.theme.ForestSurface
import com.biodino.edge.presentation.theme.ForestSurfaceGlass
import com.biodino.edge.presentation.theme.TextPrimary
import com.biodino.edge.presentation.theme.TextSecondary

@Composable
fun ScanFloatingDock(
    strings: AppStrings,
    isCameraActive: Boolean,
    isScanningPaused: Boolean,
    isGalleryMode: Boolean,
    isUsingCustomModel: Boolean,
    isEcoMode: Boolean,
    onToggleScanningPause: () -> Unit,
    onClearGalleryImage: () -> Unit,
    onLaunchGallery: () -> Unit,
    onOpenAtlas: () -> Unit,
    onOpenCalculator: () -> Unit,
    onOpenHistory: () -> Unit,
    onOpenEnrollment: () -> Unit,
    onOpenModelManager: () -> Unit,
    onToggleEcoMode: () -> Unit,
    modifier: Modifier = Modifier
) {
    val dockScrollState = rememberScrollState()
    var isMoreMenuOpen by remember { mutableStateOf(false) }

    Row(
        modifier = modifier
            .padding(horizontal = 14.dp)
            .padding(bottom = 10.dp)
            .clip(RoundedCornerShape(24.dp))
            .background(ForestSurfaceGlass)
            .border(1.dp, BorderHighlight, RoundedCornerShape(24.dp))
            .horizontalScroll(dockScrollState)
            .padding(horizontal = 8.dp, vertical = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        // Live scan
        val isLiveMode = !isGalleryMode
        DockPillButton(
            icon = Icons.Default.CameraAlt,
            label = strings.tabLiveScan,
            isActive = isLiveMode,
            activeColor = EmeraldNeon,
            onClick = onClearGalleryImage
        )

        // Gallery picker
        DockPillButton(
            icon = Icons.Default.PhotoLibrary,
            label = strings.tabGallery,
            isActive = isGalleryMode,
            activeColor = EmeraldAccent,
            onClick = onLaunchGallery
        )

        // Freeze / Resume live frame
        if (isLiveMode && isCameraActive) {
            DockPillButton(
                icon = if (isScanningPaused) Icons.Default.PlayCircle else Icons.Default.PauseCircle,
                label = if (isScanningPaused) "Resume" else "Freeze",
                isActive = isScanningPaused,
                activeColor = AlertAmber,
                onClick = onToggleScanningPause
            )
        }

        // Custom class enrollment
        DockPillButton(
            icon = Icons.Default.AddCircle,
            label = strings.tabEnrollClass,
            isActive = false,
            activeColor = EmeraldAccent,
            defaultContentColor = EmeraldAccent,
            onClick = onOpenEnrollment
        )

        // History
        DockPillButton(
            icon = Icons.Default.History,
            label = strings.tabHistory,
            isActive = false,
            activeColor = EmeraldNeon,
            onClick = onOpenHistory
        )

        // Secondary tools menu (Atlas, Dosage, Model Manager, Eco Mode)
        Box {
            DockPillButton(
                icon = Icons.Default.Tune,
                label = "",
                isActive = isUsingCustomModel || isEcoMode,
                activeColor = if (isUsingCustomModel) EmeraldAccent else EmeraldNeon,
                onClick = { isMoreMenuOpen = true }
            )

            DropdownMenu(
                expanded = isMoreMenuOpen,
                onDismissRequest = { isMoreMenuOpen = false },
                modifier = Modifier
                    .background(ForestSurface)
                    .border(1.dp, BorderHighlight, RoundedCornerShape(12.dp))
            ) {
                DropdownMenuItem(
                    text = { Text(strings.tabAtlas, color = TextPrimary, fontSize = 13.sp) },
                    leadingIcon = {
                        Icon(Icons.Default.LocalFlorist, contentDescription = null, tint = EmeraldNeon)
                    },
                    onClick = {
                        isMoreMenuOpen = false
                        onOpenAtlas()
                    }
                )
                DropdownMenuItem(
                    text = { Text(strings.tabDosage, color = TextPrimary, fontSize = 13.sp) },
                    leadingIcon = {
                        Icon(Icons.Default.Calculate, contentDescription = null, tint = EmeraldAccent)
                    },
                    onClick = {
                        isMoreMenuOpen = false
                        onOpenCalculator()
                    }
                )
                DropdownMenuItem(
                    text = {
                        Text(
                            text = if (isUsingCustomModel) strings.tabModelActive else strings.tabModelDownload,
                            color = if (isUsingCustomModel) EmeraldAccent else TextPrimary,
                            fontSize = 13.sp
                        )
                    },
                    leadingIcon = {
                        Icon(
                            imageVector = if (isUsingCustomModel) Icons.Default.CheckCircle else Icons.Default.CloudDownload,
                            contentDescription = null,
                            tint = if (isUsingCustomModel) EmeraldAccent else EmeraldNeon
                        )
                    },
                    onClick = {
                        isMoreMenuOpen = false
                        onOpenModelManager()
                    }
                )
                DropdownMenuItem(
                    text = {
                        Text(
                            text = strings.tabEcoMode,
                            color = if (isEcoMode) EmeraldNeon else TextSecondary,
                            fontSize = 13.sp
                        )
                    },
                    leadingIcon = {
                        Icon(
                            imageVector = if (isEcoMode) Icons.Default.BatterySaver else Icons.Default.BatteryChargingFull,
                            contentDescription = null,
                            tint = if (isEcoMode) EmeraldNeon else TextSecondary
                        )
                    },
                    onClick = {
                        isMoreMenuOpen = false
                        onToggleEcoMode()
                    }
                )
            }
        }
    }
}

@Composable
private fun DockPillButton(
    icon: ImageVector,
    label: String,
    isActive: Boolean,
    activeColor: Color,
    defaultContentColor: Color = TextPrimary,
    onClick: () -> Unit
) {
    val bgColor by animateColorAsState(
        targetValue = if (isActive) activeColor.copy(alpha = 0.22f) else ForestSurface,
        animationSpec = tween(180),
        label = "DockPillBg"
    )
    val borderColor by animateColorAsState(
        targetValue = if (isActive) activeColor else BorderHighlight,
        animationSpec = tween(180),
        label = "DockPillBorder"
    )
    val contentColor by animateColorAsState(
        targetValue = if (isActive) activeColor else defaultContentColor,
        animationSpec = tween(180),
        label = "DockPillContent"
    )

    Box(
        modifier = Modifier
            .clip(RoundedCornerShape(16.dp))
            .background(bgColor)
            .border(1.dp, borderColor, RoundedCornerShape(16.dp))
            .clickable(onClick = onClick)
            .padding(horizontal = if (label.isEmpty()) 10.dp else 11.dp, vertical = 7.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(
                imageVector = icon,
                contentDescription = if (label.isNotEmpty()) label else null,
                tint = contentColor,
                modifier = Modifier.size(17.dp)
            )
            if (label.isNotEmpty()) {
                Spacer(modifier = Modifier.width(5.dp))
                Text(
                    text = label,
                    color = contentColor,
                    fontSize = 11.sp,
                    fontWeight = if (isActive) FontWeight.Bold else FontWeight.Medium
                )
            }
        }
    }
}
