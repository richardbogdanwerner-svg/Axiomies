# AXIOMIES — Phase 2 Design System

**Status:** proposed design system for review  \
**Date:** 2026-12-31  \
**Related:** [SCREENS.md](SCREENS.md), [ANDROID_ARCHITECTURE.md](../phase-1/ANDROID_ARCHITECTURE.md), [PRODUCT_DECISIONS.md](../phase-0/PRODUCT_DECISIONS.md)

The design direction is calm, academic, premium-minimalist (`PD-10`). Material 3 is the base, with custom tokens. There is no generic AI dashboard look.

**Not done in this pass:** accessibility review on a device/build, contrast-tool verification, TalkBack run, and the V2 student concept test. These are open gates, not claimed results.

## 1. Color tokens

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| `primary` | deep ink blue `#1F3A5F` | soft blue `#9DB8D9` | primary actions, selected tab |
| `onPrimary` | `#FFFFFF` | `#0B1B2B` | text on primary |
| `secondary` | muted teal `#2E6E65` | `#8BC9BF` | study progress, links |
| `surface` | warm paper `#FBF9F4` | `#14181D` | screen background |
| `surfaceVariant` | `#EEEAE0` | `#222A33` | cards, chips |
| `error` | `#B3261E` | `#F2B8B5` | errors only |
| `onSurface` | `#1B1C1E` | `#E7E9EC` | body text |
| `outline` | `#8A8F98` | `#8A8F98` | dividers, borders |

Rules: color is never the only signal; pair it with text or an icon. All text pairs target WCAG 2.2 AA contrast (4.5:1 body, 3:1 large). Contrast must be verified with a tool before release.

## 2. Typography

- Body and UI: system sans-serif (`Roboto` fallback). Reading text can use the platform serif for long study briefs.
- Scale: display 28sp, title 22sp, section 18sp, body 16sp, small 14sp, caption 12sp.
- Line height: 1.5 for reading text, 1.3 for controls.
- Text supports font scaling up to 200%. No text in images. All strings live in string resources for Bahasa Indonesia and English.

## 3. Spacing, shape, elevation

- Spacing scale: 4, 8, 12, 16, 24, 32 dp.
- Screen side padding: 16 dp. Cards use 12 dp radius, 1 dp outline, no heavy shadow.
- Touch targets: at least 48 x 48 dp.
- No motion that blocks input. Streaming text appears as it arrives; the "incomplete" label stays visible.

## 4. Core components

| Component | Rules |
| --- | --- |
| Primary button | One per screen area, clear active verb. Disabled with a reason when the action is blocked. |
| Secondary / text button | Low emphasis actions. Destructive actions use the error color and always ask for confirmation. |
| Card | One topic per card: study set, chat item, usage block. |
| State block | Shows loading, empty, error, offline, or limit state with an honest message and next step. Never shows fake data. |
| Context chip | Shows a selected document or note before send with a remove button. Selected context is always visible. |
| Incomplete badge | Marks partial streamed output after stop or failure. |
| Snackbar / banner | For outcomes that need attention. Announce through accessibility services. |

## 5. Accessibility and localization

- Every interactive control has a TalkBack label and role.
- Headings are marked semantically; reading order matches visual order.
- Errors are announced and focus moves to the actionable control.
- Minimum touch target 48 dp.
- All copy exists in `id` and `en`; no hardcoded user-facing strings.
- Dates, numbers, and currency follow the user's locale.
- Reduced-motion settings are respected.

## 6. Honest states required on every screen

Each screen must define these where relevant: loading, empty, error, offline, limit reached, global AI unavailable, and success. Copy must say what happened and what the user can do next. The app does not guess balances, fake success, or call partial output complete.
