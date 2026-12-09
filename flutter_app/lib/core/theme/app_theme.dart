import 'package:flutter/material.dart';
import 'package:bizpilot/core/theme/colors.dart';

/// Light and Dark ThemeData implementing Section 9 & 9A.
class AppTheme {
  const AppTheme._();

  static const double spacing = 8.0;
  static const double screenPadding = 16.0;
  static const double cardRadius = 16.0;
  static const double buttonRadius = 14.0;

  static ThemeData light() {
    final scheme = ColorScheme.light(
      primary: BrandColors.plum,
      onPrimary: Colors.white,
      secondary: BrandColors.marigold,
      onSecondary: BrandColors.marigoldInk,
      tertiary: BrandColors.peacock,
      surface: BrandColors.surface,
      onSurface: BrandColors.ink,
      error: BrandColors.brick,
      onError: Colors.white,
      outline: BrandColors.sand,
    );
    return _baseTheme(scheme, BrandColors.cream, BrandColors.surface, BrandColors.ink);
  }

  static ThemeData dark() {
    final scheme = ColorScheme.dark(
      primary: BrandColors.darkPlumText,
      onPrimary: BrandColors.darkBg,
      secondary: BrandColors.darkMarigold,
      onSecondary: BrandColors.marigoldInk,
      tertiary: BrandColors.darkPeacock,
      surface: BrandColors.darkSurface,
      onSurface: BrandColors.darkInk,
      error: const Color(0xFFFF8A80),
      onError: BrandColors.darkBg,
      outline: BrandColors.darkElevated,
    );
    return _baseTheme(scheme, BrandColors.darkBg, BrandColors.darkSurface, BrandColors.darkInk);
  }

  static ThemeData _baseTheme(
    ColorScheme scheme,
    Color scaffoldBg,
    Color cardBg,
    Color ink,
  ) {
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: scaffoldBg,
      textTheme: TextTheme(
        headlineMedium: TextStyle(fontSize: 24, fontWeight: FontWeight.w700, color: ink),
        titleLarge: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: ink),
        titleMedium: TextStyle(fontSize: 17, fontWeight: FontWeight.w600, color: ink),
        bodyLarge: TextStyle(fontSize: 16, fontWeight: FontWeight.w400, color: ink),
        bodyMedium: TextStyle(
          fontSize: 14,
          fontWeight: FontWeight.w400,
          color: scheme.brightness == Brightness.light
              ? BrandColors.inkSecondary
              : BrandColors.darkInkSecondary,
        ),
      ),
      cardTheme: CardThemeData(
        color: cardBg,
        elevation: 1,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(cardRadius)),
        margin: EdgeInsets.zero,
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          backgroundColor: BrandColors.marigold,
          foregroundColor: BrandColors.marigoldInk,
          minimumSize: const Size(double.infinity, 56),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(buttonRadius)),
          textStyle: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          minimumSize: const Size(48, 48),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(buttonRadius)),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: scheme.brightness == Brightness.light
            ? BrandColors.sand.withValues(alpha: 0.45)
            : BrandColors.darkElevated,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(buttonRadius),
          borderSide: BorderSide.none,
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      ),
    );
  }
}
