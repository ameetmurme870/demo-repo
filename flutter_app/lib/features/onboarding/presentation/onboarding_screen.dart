import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';

class OnboardingScreen extends ConsumerStatefulWidget {
  const OnboardingScreen({super.key});

  @override
  ConsumerState<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends ConsumerState<OnboardingScreen> {
  final _nameCtrl = TextEditingController();
  final _shopCtrl = TextEditingController();
  final _phoneCtrl = TextEditingController();
  final _passCtrl = TextEditingController();
  final _upiCtrl = TextEditingController();

  bool _isLogin = false;
  bool _applyCatalog = true;
  bool _loading = false;
  String _shopType = 'kirana';
  String _lang = 'en';
  String? _error;

  static const _shopTypes = [
    ('kirana', 'Kirana / Grocery'),
    ('pharmacy', 'Pharmacy'),
    ('salon', 'Salon'),
    ('restaurant', 'Restaurant'),
    ('boutique', 'Boutique'),
  ];

  static const _languages = [
    ('en', 'English'),
    ('hi', 'हिन्दी'),
    ('kn', 'ಕನ್ನಡ'),
    ('ta', 'தமிழ்'),
  ];

  Future<void> _submit() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final api = ref.read(apiClientProvider);
      final resp = _isLogin
          ? await api.dio.post<Map<String, dynamic>>(
              '/auth/login',
              data: {'phone': _phoneCtrl.text.trim(), 'password': _passCtrl.text},
            )
          : await api.dio.post<Map<String, dynamic>>(
              '/auth/onboard',
              data: {
                'owner_name': _nameCtrl.text.trim(),
                'phone': _phoneCtrl.text.trim(),
                'password': _passCtrl.text,
                'business_name': _shopCtrl.text.trim(),
                'business_type': _shopType,
                'language': _lang,
                if (_upiCtrl.text.trim().isNotEmpty) 'upi_id': _upiCtrl.text.trim(),
                'apply_starter_catalog': _applyCatalog,
              },
            );

      final data = resp.data!;
      await api.saveToken(data['access_token'] as String);
      ref.read(businessNameProvider.notifier).state =
          _isLogin ? 'My Shop' : _shopCtrl.text.trim();
      ref.read(businessTypeProvider.notifier).state = data['business_type'] as String;
      ref.read(localeProvider.notifier).state = Locale(data['language'] as String);
      ref.read(isAuthenticatedProvider.notifier).state = true;
      if (mounted) context.go('/home');
    } catch (e) {
      setState(() => _error = 'Please check your details and connection.');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(20),
                decoration: BoxDecoration(
                  color: BrandColors.plum,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'UDYAM',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 28,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      _isLogin ? 'Welcome back to your shop' : 'Set up your shop in 1 minute',
                      style: const TextStyle(color: BrandColors.plumTint, fontSize: 16),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 16),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: _languages.map((l) {
                  final selected = _lang == l.$1;
                  return ChoiceChip(
                    label: Text(l.$2),
                    selected: selected,
                    onSelected: (_) {
                      setState(() => _lang = l.$1);
                      ref.read(localeProvider.notifier).state = Locale(l.$1);
                    },
                  );
                }).toList(),
              ),
              const SizedBox(height: 16),
              SegmentedButton<bool>(
                segments: const [
                  ButtonSegment(value: false, label: Text('New Shop')),
                  ButtonSegment(value: true, label: Text('Login')),
                ],
                selected: {_isLogin},
                onSelectionChanged: (v) => setState(() => _isLogin = v.first),
              ),
              const SizedBox(height: 16),
              if (!_isLogin) ...[
                TextField(
                  controller: _nameCtrl,
                  decoration: const InputDecoration(labelText: 'Your Name'),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _shopCtrl,
                  decoration: const InputDecoration(labelText: 'Shop Name'),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  value: _shopType,
                  decoration: const InputDecoration(labelText: 'What is your business?'),
                  items: _shopTypes
                      .map((t) => DropdownMenuItem(value: t.$1, child: Text(t.$2)))
                      .toList(),
                  onChanged: (v) => setState(() => _shopType = v ?? 'kirana'),
                ),
                const SizedBox(height: 12),
              ],
              TextField(
                controller: _phoneCtrl,
                keyboardType: TextInputType.phone,
                decoration: const InputDecoration(labelText: 'Phone Number (+91...)'),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: _passCtrl,
                obscureText: true,
                decoration: const InputDecoration(labelText: 'Password (min 6 chars)'),
              ),
              if (!_isLogin) ...[
                const SizedBox(height: 12),
                TextField(
                  controller: _upiCtrl,
                  decoration: const InputDecoration(labelText: 'UPI ID (optional, for QR bills)'),
                ),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const Text('Load starter products for my shop type'),
                  value: _applyCatalog,
                  onChanged: (v) => setState(() => _applyCatalog = v),
                ),
              ],
              if (_error != null) ...[
                const SizedBox(height: 8),
                Text(_error!, style: const TextStyle(color: BrandColors.brick)),
              ],
              const SizedBox(height: 20),
              FilledButton(
                onPressed: _loading ? null : _submit,
                child: _loading
                    ? const CircularProgressIndicator()
                    : Text(_isLogin ? 'Login' : 'Start My Shop'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
