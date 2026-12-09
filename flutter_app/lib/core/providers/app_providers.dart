import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:bizpilot/core/network/api_client.dart';

final apiClientProvider = Provider<ApiClient>((ref) => ApiClient());

final localeProvider = StateProvider<Locale>((ref) => const Locale('en'));
final themeModeProvider = StateProvider<ThemeMode>((ref) => ThemeMode.system);
final lowBandwidthProvider = StateProvider<bool>((ref) => false);
final simpleModeProvider = StateProvider<bool>((ref) => false);
final businessNameProvider = StateProvider<String>((ref) => 'My Shop');
final businessTypeProvider = StateProvider<String>((ref) => 'kirana');
final isAuthenticatedProvider = StateProvider<bool>((ref) => false);
