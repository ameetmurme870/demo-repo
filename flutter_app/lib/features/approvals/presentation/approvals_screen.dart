import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

class ApprovalsScreen extends ConsumerStatefulWidget {
  const ApprovalsScreen({super.key});

  @override
  ConsumerState<ApprovalsScreen> createState() => _ApprovalsScreenState();
}

class _ApprovalsScreenState extends ConsumerState<ApprovalsScreen> {
  List<Map<String, dynamic>> _actions = [];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final api = ref.read(apiClientProvider);
      final res = await api.dio.get<List<dynamic>>('/agent/actions');
      if (mounted) {
        setState(() => _actions = List<Map<String, dynamic>>.from(res.data ?? []));
      }
    } catch (_) {}
  }

  Future<void> _decide(String id, String verb) async {
    try {
      await ref.read(apiClientProvider).dio.post<void>('/agent/actions/$id/$verb');
      await _load();
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Approvals & AI Log')),
      body: ListView.separated(
        padding: const EdgeInsets.all(16),
        itemCount: _actions.length,
        separatorBuilder: (_, __) => const SizedBox(height: 12),
        itemBuilder: (_, i) {
          final a = _actions[i];
          final status = a['status'] as String;
          final id = a['id'] as String;
          return Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        a['tool_name'] as String,
                        style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 16),
                      ),
                      StatusChip(
                        label: status,
                        tone: status == 'pending_approval'
                            ? StatusTone.warning
                            : status == 'approved' || status == 'executed'
                                ? StatusTone.success
                                : StatusTone.danger,
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(a['reasoning'] as String? ?? ''),
                  const SizedBox(height: 12),
                  if (status == 'pending_approval')
                    Row(
                      children: [
                        Expanded(
                          child: OutlinedButton(
                            onPressed: () => _decide(id, 'reject'),
                            style: OutlinedButton.styleFrom(foregroundColor: BrandColors.brick),
                            child: const Text('Reject'),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: FilledButton(
                            onPressed: () => _decide(id, 'approve'),
                            child: const Text('Approve'),
                          ),
                        ),
                      ],
                    )
                  else if (status == 'executed')
                    OutlinedButton(
                      onPressed: () => _decide(id, 'undo'),
                      child: const Text('Undo AI Action'),
                    ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}
