import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

/// Step 1 Design Showcase: all Marigold & Plum tokens and Section 9 components.
class DesignShowcaseScreen extends ConsumerWidget {
  const DesignShowcaseScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isDark = ref.watch(themeModeProvider) == ThemeMode.dark;
    return Scaffold(
      appBar: AppBar(
        title: const Text('UDYAM Design Showcase'),
        actions: [
          IconButton(
            tooltip: 'Help: Connect WhatsApp',
            onPressed: () => showWhatsAppHelpSheet(context),
            icon: const Icon(PhosphorIconsRegular.question),
          ),
          IconButton(
            tooltip: 'Toggle Dark Mode',
            onPressed: () => ref.read(themeModeProvider.notifier).state =
                isDark ? ThemeMode.light : ThemeMode.dark,
            icon: Icon(isDark ? PhosphorIconsRegular.sun : PhosphorIconsRegular.moon),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const OfflineBanner(),
          const SizedBox(height: 12),
          const Row(
            children: [
              Expanded(
                child: BigNumberCard(
                  label: "Today's Sales",
                  value: '₹ 18,450',
                  subtitle: '+12% vs yesterday',
                ),
              ),
              SizedBox(width: 12),
              Expanded(
                child: BigNumberCard(
                  label: 'Money to Collect',
                  value: '₹ 12,800',
                  accentColor: BrandColors.chilli,
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          const Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              StatusChip(label: 'Paid', tone: StatusTone.success),
              StatusChip(label: 'Low Stock', tone: StatusTone.warning),
              StatusChip(label: 'Overdue', tone: StatusTone.danger),
              StatusChip(label: 'AI Active', tone: StatusTone.info),
              AgentStepChip(label: 'Checking stock...', done: true),
            ],
          ),
          const SizedBox(height: 16),
          DataSyncBar(
            onAddData: () {},
            onRetrieveData: () {},
          ),
          const SizedBox(height: 16),
          ApprovalCard(
            title: 'Send reminders to 8 customers',
            reason: 'Bills overdue by more than 7 days',
            confidence: 0.92,
            impact: 'Collect up to ₹ 8,400',
            onApprove: () {},
            onEdit: () {},
            onReject: () {},
          ),
        ],
      ),
    );
  }
}
