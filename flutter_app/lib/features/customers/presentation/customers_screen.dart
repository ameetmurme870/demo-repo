import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

class CustomersScreen extends ConsumerStatefulWidget {
  const CustomersScreen({super.key});

  @override
  ConsumerState<CustomersScreen> createState() => _CustomersScreenState();
}

class _CustomersScreenState extends ConsumerState<CustomersScreen> {
  List<Map<String, dynamic>> _customers = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final api = ref.read(apiClientProvider);
      final res = await api.dio.get<Map<String, dynamic>>('/customers?limit=50');
      if (mounted) {
        setState(() {
          _customers = List<Map<String, dynamic>>.from(res.data?['items'] as List? ?? []);
        });
      }
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.separated(
        padding: const EdgeInsets.all(16),
        itemCount: _customers.length,
        separatorBuilder: (_, __) => const SizedBox(height: 8),
        itemBuilder: (_, i) {
          final c = _customers[i];
          final name = c['name'] as String;
          final consent = c['consent_whatsapp'] == true;
          return Card(
            child: ListTile(
              leading: CircleAvatar(
                backgroundColor: BrandColors.plumTint,
                child: Text(name.isNotEmpty ? name[0].toUpperCase() : '?'),
              ),
              title: Text(name),
              subtitle: Text(c['phone'] as String),
              trailing: StatusChip(
                label: consent ? 'WhatsApp OK' : 'No Opt-in',
                tone: consent ? StatusTone.success : StatusTone.info,
              ),
            ),
          );
        },
      ),
    );
  }
}
