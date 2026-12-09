import 'package:flutter/material.dart';

/// Shared motion timings and curves (Section 26).
class MotionSpec {
  const MotionSpec._();

  static const Duration fast = Duration(milliseconds: 160);
  static const Duration standard = Duration(milliseconds: 280);
  static const Duration emphasis = Duration(milliseconds: 380);
  static const Curve easeOut = Curves.easeOutCubic;
  static const Curve easeInOut = Curves.easeInOut;

  static Duration resolve(BuildContext context, Duration normal, {bool lowBandwidth = false}) {
    final reduceMotion = MediaQuery.maybeDisableAnimationsOf(context) ?? false;
    if (reduceMotion || lowBandwidth) return Duration.zero;
    return normal;
  }
}
