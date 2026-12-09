import 'package:flutter/material.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';
import 'package:bizpilot/core/theme/colors.dart';

enum StatusTone { success, warning, danger, info }

/// Status badge that ALWAYS pairs colour with an icon and text label (Section 24).
class StatusChip extends StatelessWidget {
  const StatusChip({super.key, required this.label, required this.tone, this.icon});

  final String label;
  final StatusTone tone;
  final IconData? icon;

  @override
  Widget build(BuildContext context) {
    final (bg, fg, defaultIcon) = switch (tone) {
      StatusTone.success => (BrandColors.leafTint, BrandColors.leaf, PhosphorIconsRegular.checkCircle),
      StatusTone.warning => (BrandColors.chilliTint, BrandColors.chilli, PhosphorIconsRegular.warning),
      StatusTone.danger => (BrandColors.brickTint, BrandColors.brick, PhosphorIconsRegular.xCircle),
      StatusTone.info => (BrandColors.peacockTint, BrandColors.peacock, PhosphorIconsRegular.info),
    };
    return Semantics(
      label: label,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(20)),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon ?? defaultIcon, size: 15, color: fg),
            const SizedBox(width: 6),
            Text(label, style: TextStyle(color: fg, fontSize: 13, fontWeight: FontWeight.w600)),
          ],
        ),
      ),
    );
  }
}

/// Dashboard bento metric card with tabular figures and tap drill-down.
class BigNumberCard extends StatelessWidget {
  const BigNumberCard({
    super.key,
    required this.label,
    required this.value,
    this.subtitle,
    this.accentColor = BrandColors.plum,
    this.onTap,
  });

  final String label;
  final String value;
  final String? subtitle;
  final Color accentColor;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(label, style: Theme.of(context).textTheme.bodyMedium),
              const SizedBox(height: 8),
              Text(
                value,
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  color: accentColor,
                  fontFeatures: const [FontFeature.tabularFigures()],
                ),
              ),
              if (subtitle != null) ...[
                const SizedBox(height: 6),
                Text(subtitle!, style: Theme.of(context).textTheme.bodyMedium),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

/// Live agent step chip shown during SSE streaming.
class AgentStepChip extends StatelessWidget {
  const AgentStepChip({super.key, required this.label, required this.done});

  final String label;
  final bool done;

  @override
  Widget build(BuildContext context) {
    return Chip(
      avatar: Icon(
        done ? PhosphorIconsFill.checkCircle : PhosphorIconsRegular.spinnerGap,
        size: 16,
        color: done ? BrandColors.leaf : BrandColors.peacock,
      ),
      label: Text(label, style: const TextStyle(fontSize: 13)),
      backgroundColor: BrandColors.peacockTint.withValues(alpha: 0.6),
      side: BorderSide.none,
    );
  }
}

/// Human-in-the-loop ApprovalCard with reasoning, confidence, and Approve/Edit/Reject.
class ApprovalCard extends StatelessWidget {
  const ApprovalCard({
    super.key,
    required this.title,
    required this.reason,
    required this.confidence,
    required this.impact,
    required this.onApprove,
    required this.onReject,
    this.onEdit,
  });

  final String title;
  final String reason;
  final double confidence;
  final String impact;
  final VoidCallback onApprove;
  final VoidCallback onReject;
  final VoidCallback? onEdit;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Expanded(child: Text(title, style: Theme.of(context).textTheme.titleMedium)),
                const StatusChip(label: 'Needs OK', tone: StatusTone.warning),
              ],
            ),
            const SizedBox(height: 6),
            Text(reason, style: Theme.of(context).textTheme.bodyMedium),
            const SizedBox(height: 8),
            LinearProgressIndicator(
              value: confidence.clamp(0.0, 1.0),
              color: BrandColors.peacock,
              backgroundColor: BrandColors.sand,
            ),
            const SizedBox(height: 6),
            Text('Impact: $impact', style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: OutlinedButton(
                    onPressed: onReject,
                    style: OutlinedButton.styleFrom(foregroundColor: BrandColors.brick),
                    child: const Text('Reject'),
                  ),
                ),
                if (onEdit != null) ...[
                  const SizedBox(width: 8),
                  Expanded(child: OutlinedButton(onPressed: onEdit, child: const Text('Edit'))),
                ],
                const SizedBox(width: 8),
                Expanded(child: FilledButton(onPressed: onApprove, child: const Text('Approve'))),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

/// Accessible 48x48dp quantity stepper for Quick Bill.
class QtyStepper extends StatelessWidget {
  const QtyStepper({super.key, required this.qty, required this.onChanged});

  final double qty;
  final ValueChanged<double> onChanged;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        IconButton(
          constraints: const BoxConstraints(minWidth: 48, minHeight: 48),
          tooltip: 'Decrease quantity',
          onPressed: () => onChanged((qty - 1).clamp(0, 9999)),
          icon: const Icon(PhosphorIconsRegular.minusCircle),
        ),
        Text(
          qty % 1 == 0 ? qty.toInt().toString() : qty.toStringAsFixed(2),
          style: const TextStyle(
            fontSize: 16,
            fontWeight: FontWeight.w700,
            fontFeatures: [FontFeature.tabularFigures()],
          ),
        ),
        IconButton(
          constraints: const BoxConstraints(minWidth: 48, minHeight: 48),
          tooltip: 'Increase quantity',
          onPressed: () => onChanged(qty + 1),
          icon: const Icon(PhosphorIconsRegular.plusCircle, color: BrandColors.plum),
        ),
      ],
    );
  }
}

/// Peacock AI Assistant orb (never generic sparkle icon).
class PeacockAiOrb extends StatelessWidget {
  const PeacockAiOrb({super.key, this.size = 44, this.active = false});

  final double size;
  final bool active;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: BrandColors.peacock,
        boxShadow: active
            ? [BoxShadow(color: BrandColors.peacock.withValues(alpha: 0.4), blurRadius: 12, spreadRadius: 2)]
            : null,
      ),
      child: Icon(PhosphorIconsFill.microphone, color: Colors.white, size: size * 0.48),
    );
  }
}

/// Add & Retrieve Data quick bar for instant sync/fetch.
class DataSyncBar extends StatelessWidget {
  const DataSyncBar({super.key, required this.onAddData, required this.onRetrieveData});

  final VoidCallback onAddData;
  final VoidCallback onRetrieveData;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: OutlinedButton.icon(
            onPressed: onAddData,
            icon: const Icon(PhosphorIconsRegular.plusCircle),
            label: const Text('Add Data'),
          ),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: OutlinedButton.icon(
            onPressed: onRetrieveData,
            icon: const Icon(PhosphorIconsRegular.cloudArrowDown),
            label: const Text('Retrieve Data'),
          ),
        ),
      ],
    );
  }
}

/// Friendly EmptyState, ErrorState, SkeletonLoader, OfflineBanner, and WhatsApp Help modal.
class EmptyState extends StatelessWidget {
  const EmptyState({super.key, required this.message, required this.actionLabel, required this.onAction});
  final String message;
  final String actionLabel;
  final VoidCallback onAction;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(PhosphorIconsRegular.storefront, size: 48, color: BrandColors.plum),
            const SizedBox(height: 12),
            Text(message, textAlign: TextAlign.center, style: Theme.of(context).textTheme.bodyLarge),
            const SizedBox(height: 12),
            FilledButton(onPressed: onAction, child: Text(actionLabel)),
          ],
        ),
      ),
    );
  }
}

class OfflineBanner extends StatelessWidget {
  const OfflineBanner({super.key});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      color: BrandColors.chilliTint,
      child: const Row(
        children: [
          Icon(PhosphorIconsRegular.wifiSlash, size: 16, color: BrandColors.chilli),
          SizedBox(width: 8),
          Text('You are offline. Changes will sync later.', style: TextStyle(color: BrandColors.chilli)),
        ],
      ),
    );
  }
}

void showWhatsAppHelpSheet(BuildContext context) {
  showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    builder: (ctx) => Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('How to Connect WhatsApp Business', style: Theme.of(ctx).textTheme.titleLarge),
          const SizedBox(height: 12),
          const Text('1. Go to Settings -> Connect WhatsApp Business.'),
          const SizedBox(height: 6),
          const Text('2. Open Meta Developer Portal -> WhatsApp -> API Setup to copy your Phone Number ID and Access Token.'),
          const SizedBox(height: 6),
          const Text('3. Paste them in Settings and tap Save. Your credentials are encrypted at rest on the server.'),
          const SizedBox(height: 6),
          const Text('4. Set your webhook URL to /api/v1/webhooks/whatsapp for live customer replies.'),
          const SizedBox(height: 16),
          FilledButton(onPressed: () => Navigator.pop(ctx), child: const Text('Got it')),
        ],
      ),
    ),
  );
}
