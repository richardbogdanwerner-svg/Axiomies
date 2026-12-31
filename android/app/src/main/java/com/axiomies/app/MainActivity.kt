package com.axiomies.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import com.axiomies.app.ui.AxiomiesApp
import com.axiomies.app.ui.theme.AxiomiesTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            AxiomiesTheme {
                AxiomiesApp()
            }
        }
    }
}
