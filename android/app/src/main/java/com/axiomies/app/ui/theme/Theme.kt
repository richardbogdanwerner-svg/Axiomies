package com.axiomies.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

// Tokens follow docs/phase-2/DESIGN_SYSTEM.md. Contrast must be verified with a tool
// and the screens reviewed for accessibility before release.
private val LightColors = lightColorScheme(
    primary = Color(0xFF1F3A5F),
    onPrimary = Color(0xFFFFFFFF),
    secondary = Color(0xFF2E6E65),
    surface = Color(0xFFFBF9F4),
    surfaceVariant = Color(0xFFEEEAE0),
    onSurface = Color(0xFF1B1C1E),
    error = Color(0xFFB3261E),
    outline = Color(0xFF8A8F98),
)

private val DarkColors = darkColorScheme(
    primary = Color(0xFF9DB8D9),
    onPrimary = Color(0xFF0B1B2B),
    secondary = Color(0xFF8BC9BF),
    surface = Color(0xFF14181D),
    surfaceVariant = Color(0xFF222A33),
    onSurface = Color(0xFFE7E9EC),
    error = Color(0xFFF2B8B5),
    outline = Color(0xFF8A8F98),
)

private val AxiomiesTypography = Typography(
    headlineMedium = TextStyle(fontSize = 28.sp, lineHeight = 34.sp, fontWeight = FontWeight.SemiBold),
    titleLarge = TextStyle(fontSize = 22.sp, lineHeight = 28.sp, fontWeight = FontWeight.SemiBold),
    titleMedium = TextStyle(fontSize = 18.sp, lineHeight = 24.sp, fontWeight = FontWeight.Medium),
    bodyLarge = TextStyle(fontSize = 16.sp, lineHeight = 24.sp),
    bodySmall = TextStyle(fontSize = 14.sp, lineHeight = 20.sp),
    labelSmall = TextStyle(fontSize = 12.sp, lineHeight = 16.sp),
)

@Composable
fun AxiomiesTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = if (isSystemInDarkTheme()) DarkColors else LightColors,
        typography = AxiomiesTypography,
        content = content,
    )
}
