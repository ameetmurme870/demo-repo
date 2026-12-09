import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:bizpilot/core/providers/app_providers.dart';

class SettingsScreen extends ConsumerStatefulWidget {
  const SettingsScreen({super.key});

  @override
  ConsumerState<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends ConsumerState<SettingsScreen> {
  final _waPhoneIdCtrl = TextEditingController();
  final _waTokenCtrl = TextEditingController();
  bool _aiPaused = false;

  Future<void> _connectWhatsapp() async {
    try {
      await ref.read(apiClientProvider).dio.put<void>(
        '/integrations/whatsapp',
        data: {
          'config': {
            'phone_number_id': _waPhoneIdCtrl.text.trim(),
            'access_token': _waTokenCtrl.text.trim(),
          },
        },
      );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('WhatsApp Business connected securely!')),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Could not save WhatsApp settings.')),
        );
      }
    }
  }

  Future<void> _toggleAiPause(bool paused) async {
    setState(() => _aiPaused = paused);
    try {
      await ref.read(apiClientProvider).dio.post<void>(
        '/settings/ai-pause',
        data: {'paused': paused},
      );
    } catch (_) {}
  }

  @override
  Widget build(BuildContext context) {
    final simple = ref.watch(simpleModeProvider);
    final lowBw = ref.watch(lowBandwidthProvider);
    final dark = ref.watch(themeModeProvider) == ThemeMode.dark;

    return Scaffold(
      appBar: AppBar(title: const Text('Settings & Integrations')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text('Connect WhatsApp Business', style: TextStyle(fontWeight: FontWeight.w700)),
          const SizedBox(height: 8),
          TextField(
            controller: _waPhoneIdCtrl,
            decoration: const InputDecoration(labelText: 'WhatsApp Phone Number ID'),
          ),
          const SizedBox(height: 8),
          TextField(
            controller: _waTokenCtrl,
            obscureText: true,
            decoration: const InputDecoration(labelText: 'WhatsApp Access Token'),
          ),
          const SizedBox(height: 8),
          FilledButton(onPressed: _connectWhatsapp, child: const Text('Save WhatsApp')),
          const Divider(height: 32),
          SwitchListTile(
            title: const Text('Simple Mode (large buttons)'),
            value: simple,
            onChanged: (v) => ref.read(simpleModeProvider.notifier).state = v,
          ),
          SwitchListTile(
            title: const Text('Low-Bandwidth Mode (no animations)'),
            value: lowBw,
            onChanged: (v) => ref.read(lowBandwidthProvider.notifier).state = v,
          ),
          SwitchListTile(
            title: const Text('Dark Mode'),
            value: dark,
            onChanged: (v) =>
                ref.read(themeModeProvider.notifier).state = v ? ThemeMode.dark : ThemeMode.light,
          ),
          SwitchListTile(
            title: const Text('Pause AI Assistant (Kill Switch)'),
            value: _aiPaused,
            onChanged: _toggleAiPause,
          ),
          const SizedBox(height: 16),
          OutlinedButton(
            onPressed: () async {
              await ref.read(apiClientProvider).clearToken();
              ref.read(isAuthenticatedProvider.notifier).state = false;
              if (context.mounted) context.go('/onboarding');
            },
            child: const Text('Logout'),
          ),
        ],
      ),
    );
  }
}
