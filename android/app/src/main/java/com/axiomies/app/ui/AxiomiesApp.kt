package com.axiomies.app.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import com.axiomies.app.R

enum class Destination(val route: String, val labelRes: Int) {
    STUDY("study", R.string.tab_study),
    CHATS("chats", R.string.tab_chats),
    USAGE("usage", R.string.tab_usage),
    SETTINGS("settings", R.string.tab_settings),
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AxiomiesApp() {
    val nav = rememberNavController()
    val backStack by nav.currentBackStackEntryAsState()
    val current = backStack?.destination?.route

    Scaffold(
        topBar = { TopAppBar(title = { Text(stringResource(R.string.app_name)) }) },
        bottomBar = {
            NavigationBar {
                Destination.entries.forEach { dest ->
                    NavigationBarItem(
                        selected = current == dest.route,
                        onClick = { nav.navigate(dest.route) { launchSingleTop = true } },
                        icon = {},
                        label = { Text(stringResource(dest.labelRes)) },
                    )
                }
            }
        },
    ) { padding ->
        NavHost(
            navController = nav,
            startDestination = Destination.STUDY.route,
            modifier = Modifier.fillMaxSize().padding(padding),
        ) {
            composable(Destination.STUDY.route) { StudyScreen() }
            composable(Destination.CHATS.route) { ChatsScreen() }
            composable(Destination.USAGE.route) { UsageScreen() }
            composable(Destination.SETTINGS.route) { SettingsScreen() }
        }
    }
}

// Screens below show honest empty and loading states only. Backend calls are not wired yet.

@Composable
private fun StudyScreen() {
    StateScreen(
        title = stringResource(R.string.study_title),
        empty = stringResource(R.string.study_empty),
        action = stringResource(R.string.study_create),
    )
}

@Composable
private fun ChatsScreen() {
    StateScreen(
        title = stringResource(R.string.chats_title),
        empty = stringResource(R.string.chats_empty),
        action = stringResource(R.string.chats_new),
    )
}

@Composable
private fun UsageScreen() {
    StateScreen(
        title = stringResource(R.string.usage_title),
        empty = stringResource(R.string.usage_loading),
        action = null,
    )
}

@Composable
private fun SettingsScreen() {
    StateScreen(
        title = stringResource(R.string.settings_title),
        empty = stringResource(R.string.settings_loading),
        action = null,
    )
}

@Composable
private fun StateScreen(title: String, empty: String, action: String?) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
    ) {
        Text(text = title, style = MaterialTheme.typography.headlineMedium)
        Card(modifier = Modifier.fillMaxWidth().padding(top = 16.dp)) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(text = empty, style = MaterialTheme.typography.bodyLarge)
                if (action != null) {
                    Button(
                        onClick = { /* Not wired yet: requires backend connection. */ },
                        modifier = Modifier.padding(top = 16.dp),
                    ) {
                        Text(action)
                    }
                }
            }
        }
    }
}
