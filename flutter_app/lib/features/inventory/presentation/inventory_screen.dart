import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

class InventoryScreen extends ConsumerStatefulWidget {
  const InventoryScreen({super.key});

  @override
  ConsumerState<InventoryScreen> createState() => _InventoryScreenState();
}

class _InventoryScreenState extends ConsumerState<InventoryScreen> {
  List<Map<String, dynamic>> _all = [];
  List<Map<String, dynamic>> _low = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final api = ref.read(apiClientProvider);
      final allRes = await api.dio.get<Map<String, dynamic>>('/products?limit=50');
      final lowRes = await api.dio.get<List<dynamic>>('/products/alerts/low-stock');
      if (mounted) {
        setState(() {
          _all = List<Map<String, dynamic>>.from(allRes.data?['items'] as List? ?? []);
          _low = List<Map<String, dynamic>>.from(lowRes.data ?? []);
        });
      }
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return DefaultTabController(
      length: 2,
      child: Column(
        children: [
          TabBar(tabs: [Tab(text: 'All (${_all.length})'), Tab(text: 'Low Stock (${_low.length})')]),
          Expanded(
            child: TabBarView(
              children: [_buildList(_all), _buildList(_low)],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildList(List<Map<String, dynamic>> items) {
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.separated(
        padding: const EdgeInsets.all(16),
        itemCount: items.length,
        separatorBuilder: (_, __) => const SizedBox(height: 8),
        itemBuilder: (_, i) {
          final p = items[i];
          final qty = (p['stock_qty'] as num).toDouble();
          final reorder = (p['reorder_point'] as num).toDouble();
          final isLow = qty <= reorder;
          return Card(
            child: ListTile(
              title: Text(p['name'] as String),
              subtitle: Text('₹${p['price']} / ${p['unit']}'),
              trailing: StatusChip(
                label: '${qty.toStringAsFixed(1)} ${p['unit']}',
                tone: isLow ? StatusTone.warning : StatusTone.success,
              ),
            ),
          );
        },
      ),
    );
  }
}
