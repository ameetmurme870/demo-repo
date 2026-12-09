# Accessibility Report (`ACCESSIBILITY_REPORT.md`)

## Implemented WCAG 2.2 AA Controls
- **Colour & Contrast**: Marigold & Plum palette (`#231A24` ink on `#FAF5EB` cream / `#FFFFFF` surface; `#2B1020` ink on `#F5A623` marigold) avoids low-contrast pairings.
- **Not Colour Alone**: `StatusChip` (`lib/widgets/biz_widgets.dart`) always pairs colour with an explicit Phosphor icon and text label.
- **Touch Targets**: `QtyStepper` (`48x48dp`), `FilledButton` (`56dp` height), `OutlinedButton` (`48dp` min height).
- **Motion & Low-Bandwidth**: `MotionSpec.resolve(context, ...)` honours `MediaQuery.disableAnimations` and the in-app Low-Bandwidth toggle.
- **Multilingual**: Full ARB files for English (`en`), Hindi (`hi`), Kannada (`kn`), and Tamil (`ta`).
- **Automated Tests**: `flutter_app/test/widget_test.dart` asserts `androidTapTargetGuideline` and `textContrastGuideline`.

## Honest Verification Status
- Code-level compliance is implemented and `widget_test.dart` is ready, but `flutter test` and manual Android TalkBack walkthroughs were **not** executed on this machine because the Flutter SDK / Android emulator is not installed here. Run `flutter test` and TalkBack QA on a Flutter-equipped device before store release.
