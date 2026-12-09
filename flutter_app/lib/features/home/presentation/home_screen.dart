import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:go_router/go_router.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

class HomeScreen extends ConsumerStatefulWidget {
  const HomeScreen({super.key});

  @override
  ConsumerState<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends ConsumerState<HomeScreen> {
  final _tts = FlutterTts();
  Map<String, dynamic> _summary = const {
    'today_sales': 0.0,
    'money_to_collect': 0.0,
    'low_stock_count': 0,
    'expiring_soon_count': 0,
  };
  String _briefing = 'Loading today\'s briefing...';
  int _pendingApprovals = 0;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final api = ref.read(apiClientProvider);
      final sum = await api.dio.get<Map<String, dynamic>>('/dashboard/summary');
      final brief = await api.dio.get<Map<String, dynamic>>('/briefing');
      final acts = await api.dio.get<List<dynamic>>('/agent/actions?status=pending_approval');
      if (mounted) {
        setState(() {
          _summary = sum.data ?? _summary;
          _briefing = (brief.data?['briefing'] as String?) ?? _briefing;
          _pendingApprovals = acts.data?.length ?? 0;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _briefing = 'Pull down to refresh when online.');
    }
  }

  @override
  Widget build(BuildContext context) {
    final simple = ref.watch(simpleModeProvider);
    final sales = (_summary['today_sales'] as num?)?.toDouble() ?? 0.0;
    final dues = (_summary['money_to_collect'] as num?)?.toDouble() ?? 0.0;
    final low = (_summary['low_stock_count'] as num?)?.toInt() ?? 0;
    final exp = (_summary['expiring_soon_count'] as num?)?.toInt() ?? 0;

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                colors: [BrandColors.plum, BrandColors.plumDeep],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ),
              borderRadius: BorderRadius.circular(16),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Today\'s Sales',
                  style: TextStyle(color: BrandColors.plumTint, fontSize: 15),
                ),
                const SizedBox(height: 6),
                Text(
                  '₹ ${sales.toStringAsFixed(0)}',
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 32,
                    fontWeight: FontWeight.w800,
                    fontFeatures: [FontFeature.tabularFigures()],
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Card(
            color: BrandColors.peacockTint.withValues(alpha: 0.55),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Row(
                children: [
                  const PeacockAiOrb(size: 38),
                  const SizedBox(width: 12),
                  Expanded(child: Text(_briefing, style: const TextStyle(fontSize: 15))),
                  IconButton(
                    tooltip: 'Listen to briefing',
                    onPressed: () => _tts.speak(_briefing),
                    icon: const Icon(PhosphorIconsRegular.speakerHigh, color: BrandColors.peacock),
                  ),
                ],
              ),
            ),
          ),
          if (_pendingApprovals > 0) ...[
            const SizedBox(height: 12),
            Card(
              color: BrandColors.chilliTint,
              child: ListTile(
                leading: const Icon(PhosphorIconsFill.warning, color: BrandColors.chilli),
                title: Text('$_pendingApprovals actions need your OK'),
                trailing: const Icon(PhosphorIconsRegular.caretRight),
                onTap: () => context.push('/approvals'),
              ),
            ),
          ],
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(
                child: BigNumberCard(
                  label: 'Money to Collect',
                  value: '₹ ${dues.toStringAsFixed(0)}',
                  accentColor: BrandColors.chilli,
                  onTap: () => context.go('/customers'),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: BigNumberCard(
                  label: 'Low Stock',
                  value: '$low',
                  subtitle: 'Items to reorder',
                  accentColor: BrandColors.brick,
                  onTap: () => context.go('/stock'),
                ),
              ),
            ],
          ),
          if (!simple) ...[
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(
                  child: BigNumberCard(
                    label: 'Expiring Soon',
                    value: '$exp',
                    accentColor: BrandColors.peacock,
                    onTap: () => context.go('/stock'),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: BigNumberCard(
                    label: 'Reports & Leaks',
                    value: 'View',
                    accentColor: BrandColors.plum,
                    onTap: () => context.push('/reports'),
                  ),
                ),
              ],
            ),
          ],
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: () => context.go('/bills'),
            icon: const Icon(PhosphorIconsBold.plus),
            label: const Text('New Bill'),
          ),
        ],
      ),
    );
  }
}
