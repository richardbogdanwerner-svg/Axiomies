# AXIOMIES Android App (MVP source)

Native Android app source in Kotlin with Jetpack Compose and Material 3. It follows the Phase 1 Android architecture and the Phase 2 design system.

**State:** source only. It was **not compiled, run, or visually reviewed** because this environment has no JDK, Gradle, or Android SDK. Screen behavior, accessibility review on a device, and the V2 student concept test are not done.

## Source layout

- `app/src/main/java/com/axiomies/app/MainActivity.kt` — entry activity.
- `app/src/main/java/com/axiomies/app/ui/theme/Theme.kt` — Material 3 color and type tokens from `docs/phase-2/DESIGN_SYSTEM.md`.
- `app/src/main/java/com/axiomies/app/ui/AxiomiesApp.kt` — four destinations (Study, Chats, Usage, Settings) with honest empty, loading, error, limit, and offline states. Network calls to the backend are not wired yet.
- `app/src/main/res/values/strings.xml` and `values-in/strings.xml` — English and Bahasa Indonesia strings.

## Dependency versions

Read from the official Google Maven and Maven Central metadata on 2026-12-31: Android Gradle Plugin 9.5.3, Kotlin 2.5.0, Compose BOM 2026.12.00, activity-compose 1.13.1, navigation-compose 2.10.2, core-ktx 1.20.0. The compatible Gradle distribution version and the Android SDK platform must be confirmed in an Android build environment before the first build.

## Not included yet

- No backend network client, local Room cache, or token storage implementation.
- No Gradle wrapper binary.
- No signed release or Play configuration (OPEN-09).
- No real AI provider.
