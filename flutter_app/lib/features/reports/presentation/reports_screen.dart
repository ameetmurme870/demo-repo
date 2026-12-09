import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

class ReportsScreen extends ConsumerStatefulWidget {
  const ReportsScreen({super.key});

  @override
  ConsumerState<ReportsScreen> createState() => _ReportsScreenState();
}

class _ReportsScreenState extends ConsumerState<ReportsScreen> {
  Map<String, dynamic>? _pnl;
  Map<String, dynamic>? _health;
  List<Map<String, dynamic>> _leaks = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final api = ref.read(apiClientProvider);
      final p = await api.dio.get<Map<String, dynamic>>('/reports/pnl?days=30');
      final h = await api.dio.get<Map<String, dynamic>>('/reports/health-score');
      final l = await api.dio.get<List<dynamic>>('/reports/leaks');
      if (mounted) {
        setState(() {
          _pnl = p.data;
          _health = h.data;
          _leaks = List<Map<String, dynamic>>.from(l.data ?? []);
        });
      }
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Reports & Health')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (_health != null)
            BigNumberCard(
              label: 'Business Health Score',
              value: '${_health!['score']} / 100',
              subtitle: (_health!['fixes'] as List?)?.join(' • '),
              accentColor: BrandColors.peacock,
            ),
          const SizedBox(height: 12),
          if (_pnl != null)
            BigNumberCard(
              label: '30-Day Net Profit',
              value: '₹ ${_pnl!['net_profit']}',
              subtitle: 'Revenue: ₹${_pnl!['revenue']} • GST: ₹${_pnl!['gst_collected']}',
              accentColor: BrandColors.leaf,
            ),
          const SizedBox(height: 16),
          const Text(
            'Money-Leak Detector',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
          const SizedBox(height: 8),
          if (_leaks.isEmpty)
            const Card(
              child: ListTile(title: Text('No money leaks detected.')),
            )
          else
            ..._leaks.map(
              (f) => Card(
                margin: const EdgeInsets.only(bottom: 8),
                child: ListTile(
                  title: Text(f['detail'] as String? ?? ''),
                  trailing: StatusChip(
                    label: '₹${f['rupee_impact']}',
                    tone: StatusTone.danger,
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}
