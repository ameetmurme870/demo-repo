import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

class BillsScreen extends ConsumerStatefulWidget {
  const BillsScreen({super.key});

  @override
  ConsumerState<BillsScreen> createState() => _BillsScreenState();
}

class _BillsScreenState extends ConsumerState<BillsScreen> {
  List<Map<String, dynamic>> _products = [];
  List<Map<String, dynamic>> _invoices = [];
  final Map<String, double> _cart = {};
  String _paymentMethod = 'cash';
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final api = ref.read(apiClientProvider);
      final p = await api.dio.get<Map<String, dynamic>>('/products?limit=40');
      final inv = await api.dio.get<Map<String, dynamic>>('/invoices?limit=20');
      if (mounted) {
        setState(() {
          _products = List<Map<String, dynamic>>.from(p.data?['items'] as List? ?? []);
          _invoices = List<Map<String, dynamic>>.from(inv.data?['items'] as List? ?? []);
        });
      }
    } catch (_) {}
  }

  double get _total {
    var sum = 0.0;
    for (final p in _products) {
      final qty = _cart[p['id']] ?? 0;
      if (qty > 0) {
        final price = (p['price'] as num).toDouble();
        final gst = (p['gst_rate'] as num?)?.toDouble() ?? 0.0;
        sum += qty * price * (1 + gst / 100);
      }
    }
    return sum;
  }

  Future<void> _generateBill() async {
    final items = _cart.entries
        .where((e) => e.value > 0)
        .map((e) => {'product_id': e.key, 'qty': e.value})
        .toList();
    if (items.isEmpty) return;

    setState(() => _saving = true);
    try {
      final api = ref.read(apiClientProvider);
      await api.dio.post<Map<String, dynamic>>(
        '/invoices',
        data: {
          'items': items,
          'payment_method': _paymentMethod,
          'idempotency_key': 'app-${DateTime.now().millisecondsSinceEpoch}',
        },
      );
      _cart.clear();
      await _load();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Bill created and stock updated')),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Could not create bill. Check stock.')),
        );
      }
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return DefaultTabController(
      length: 2,
      child: Column(
        children: [
          const TabBar(tabs: [Tab(text: 'Quick Bill'), Tab(text: 'Recent Bills')]),
          Expanded(
            child: TabBarView(
              children: [
                Column(
                  children: [
                    Expanded(
                      child: ListView.separated(
                        padding: const EdgeInsets.all(16),
                        itemCount: _products.length,
                        separatorBuilder: (_, __) => const SizedBox(height: 8),
                        itemBuilder: (_, i) {
                          final p = _products[i];
                          final id = p['id'] as String;
                          final qty = _cart[id] ?? 0;
                          return Card(
                            child: ListTile(
                              title: Text(p['name'] as String),
                              subtitle: Text('₹${p['price']} / ${p['unit']} • Stock: ${p['stock_qty']}'),
                              trailing: QtyStepper(
                                qty: qty,
                                onChanged: (v) => setState(() => _cart[id] = v),
                              ),
                            ),
                          );
                        },
                      ),
                    ),
                    Container(
                      padding: const EdgeInsets.all(16),
                      color: Theme.of(context).cardColor,
                      child: Column(
                        children: [
                          Wrap(
                            spacing: 8,
                            children: ['cash', 'upi', 'card', 'credit'].map((m) {
                              return ChoiceChip(
                                label: Text(m.toUpperCase()),
                                selected: _paymentMethod == m,
                                onSelected: (_) => setState(() => _paymentMethod = m),
                              );
                            }).toList(),
                          ),
                          const SizedBox(height: 10),
                          FilledButton.icon(
                            onPressed: _saving || _total <= 0 ? null : _generateBill,
                            icon: const Icon(PhosphorIconsBold.receipt),
                            label: Text('Generate Bill • ₹${_total.toStringAsFixed(2)}'),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                ListView.separated(
                  padding: const EdgeInsets.all(16),
                  itemCount: _invoices.length,
                  separatorBuilder: (_, __) => const SizedBox(height: 8),
                  itemBuilder: (_, i) {
                    final inv = _invoices[i];
                    final status = inv['status'] as String;
                    return Card(
                      child: ListTile(
                        title: Text(inv['invoice_no'] as String),
                        subtitle: Text('₹ ${inv['total']}'),
                        trailing: StatusChip(
                          label: status.toUpperCase(),
                          tone: status == 'paid' ? StatusTone.success : StatusTone.warning,
                        ),
                      ),
                    );
                  },
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
