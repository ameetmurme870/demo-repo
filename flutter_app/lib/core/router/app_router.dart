import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/features/approvals/presentation/approvals_screen.dart';
import 'package:bizpilot/features/billing/presentation/bills_screen.dart';
import 'package:bizpilot/features/chat/presentation/chat_screen.dart';
import 'package:bizpilot/features/customers/presentation/customers_screen.dart';
import 'package:bizpilot/features/home/presentation/home_screen.dart';
import 'package:bizpilot/features/inventory/presentation/inventory_screen.dart';
import 'package:bizpilot/features/onboarding/presentation/onboarding_screen.dart';
import 'package:bizpilot/features/reports/presentation/reports_screen.dart';
import 'package:bizpilot/features/settings/presentation/settings_screen.dart';
import 'package:bizpilot/features/showcase/presentation/design_showcase_screen.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

final routerProvider = Provider<GoRouter>((ref) {
  final authed = ref.watch(isAuthenticatedProvider);
  return GoRouter(
    initialLocation: authed ? '/home' : '/onboarding',
    routes: [
      GoRoute(path: '/onboarding', builder: (_, __) => const OnboardingScreen()),
      GoRoute(path: '/approvals', builder: (_, __) => const ApprovalsScreen()),
      GoRoute(path: '/reports', builder: (_, __) => const ReportsScreen()),
      GoRoute(path: '/settings', builder: (_, __) => const SettingsScreen()),
      GoRoute(path: '/showcase', builder: (_, __) => const DesignShowcaseScreen()),
      ShellRoute(
        builder: (context, state, child) => _MainShell(location: state.uri.path, child: child),
        routes: [
          GoRoute(path: '/home', builder: (_, __) => const HomeScreen()),
          GoRoute(path: '/bills', builder: (_, __) => const BillsScreen()),
          GoRoute(path: '/chat', builder: (_, __) => const ChatScreen()),
          GoRoute(path: '/stock', builder: (_, __) => const InventoryScreen()),
          GoRoute(path: '/customers', builder: (_, __) => const CustomersScreen()),
        ],
      ),
    ],
  );
});

class _MainShell extends ConsumerWidget {
  const _MainShell({required this.location, required this.child});

  final String location;
  final Widget child;

  int get _index {
    if (location.startsWith('/bills')) return 1;
    if (location.startsWith('/chat')) return 2;
    if (location.startsWith('/stock')) return 3;
    if (location.startsWith('/customers')) return 4;
    return 0;
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final shopName = ref.watch(businessNameProvider);
    return Scaffold(
      appBar: AppBar(
        title: Text(shopName, style: const TextStyle(fontWeight: FontWeight.w700)),
        actions: [
          IconButton(
            tooltip: 'Help: Connect WhatsApp',
            onPressed: () => showWhatsAppHelpSheet(context),
            icon: const Icon(PhosphorIconsRegular.question),
          ),
          IconButton(
            tooltip: 'Approvals inbox',
            onPressed: () => context.push('/approvals'),
            icon: const Badge(
              label: Text('!'),
              child: Icon(PhosphorIconsRegular.bell),
            ),
          ),
          IconButton(
            tooltip: 'Settings',
            onPressed: () => context.push('/settings'),
            icon: const Icon(PhosphorIconsRegular.gearSix),
          ),
        ],
      ),
      body: child,
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index,
        onDestinationSelected: (idx) {
          const paths = ['/home', '/bills', '/chat', '/stock', '/customers'];
          context.go(paths[idx]);
        },
        destinations: const [
          NavigationDestination(
            icon: Icon(PhosphorIconsRegular.house),
            selectedIcon: Icon(PhosphorIconsFill.house, color: BrandColors.plum),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(PhosphorIconsRegular.receipt),
            selectedIcon: Icon(PhosphorIconsFill.receipt, color: BrandColors.plum),
            label: 'Bills',
          ),
          NavigationDestination(
            icon: PeacockAiOrb(size: 40),
            selectedIcon: PeacockAiOrb(size: 44, active: true),
            label: 'Ask AI',
          ),
          NavigationDestination(
            icon: Icon(PhosphorIconsRegular.package),
            selectedIcon: Icon(PhosphorIconsFill.package, color: BrandColors.plum),
            label: 'Stock',
          ),
          NavigationDestination(
            icon: Icon(PhosphorIconsRegular.users),
            selectedIcon: Icon(PhosphorIconsFill.users, color: BrandColors.plum),
            label: 'Customers',
          ),
        ],
      ),
    );
  }
}
