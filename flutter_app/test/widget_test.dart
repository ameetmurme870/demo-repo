import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:bizpilot/app.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

void main() {
  testWidgets('Onboarding renders and meets tap target & contrast guidelines', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: BizPilotApp()));
    await tester.pumpAndSettle();

    expect(find.text('UDYAM'), findsOneWidget);
    expect(find.text('What is your business?'), findsOneWidget);

    await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
    await expectLater(tester, meetsGuideline(textContrastGuideline));
  });

  testWidgets('QtyStepper updates quantity with 48x48dp accessible targets', (tester) async {
    var current = 1.0;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: QtyStepper(qty: current, onChanged: (v) => current = v),
        ),
      ),
    );

    await tester.tap(find.byTooltip('Increase quantity'));
    expect(current, 2.0);
    await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
  });
}
