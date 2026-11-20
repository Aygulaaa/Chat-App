// Captures the README screenshots from the real app, fed with demo data.
//
//   cd frontend
//   flutter drive --driver=test_driver/screenshots.dart \
//     --target=integration_test/screenshots_test.dart -d <simulator id>
//
// PNGs land in frontend/build/screenshots/. No real backend is contacted —
// see integration_test/demo/demo_backend.dart.

import 'package:flutter/material.dart';
import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hive_ce_flutter/hive_ce_flutter.dart';
import 'package:integration_test/integration_test.dart';
import 'package:my_chat_app/core/constants/api_config.dart';
import 'package:my_chat_app/core/di/global_provider.dart';
import 'package:my_chat_app/core/router/app_router.dart';
import 'package:my_chat_app/core/theme/palette_provider.dart';
import 'package:my_chat_app/features/auth/presentation/providers/auth_provider.dart';
import 'package:my_chat_app/features/chat/presentation/providers/chat_provider.dart';
import 'package:my_chat_app/features/chat/presentation/widgets/message/sticker_picker.dart';
import 'package:my_chat_app/features/notification/presentation/providers/notification_provider.dart';
import 'package:my_chat_app/features/settings/presentation/providers/settings_provider.dart';
import 'package:my_chat_app/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'demo/demo_backend.dart';

void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  /// Lets real time pass (network images, animations) while pumping frames.
  Future<void> idle(WidgetTester tester, [int ms = 1600]) async {
    for (var i = 0; i < ms ~/ 100; i++) {
      await Future<void>.delayed(const Duration(milliseconds: 100));
      await tester.pump();
    }
  }

  testWidgets('README screenshots', (tester) async {
    await Hive.initFlutter();
    for (final box in const [
      'chats_cache',
      'messages_cache',
      'user_profile_cache',
      'contacts_cache',
      'local_auth_cache',
    ]) {
      await (await Hive.openBox<String>(box)).clear();
    }
    await dotenv.load(fileName: '.env');
    await ApiConfig.init();

    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('recent_stickers');
    await prefs.remove('darkPalette');

    final demo = await DemoBackend.start();
    addTearDown(demo.close);

    final api = DemoApiClient(demo);
    final container = ProviderContainer(
      overrides: [
        apiClientProvider.overrideWithValue(api),
        chatSocketDataSourceProvider.overrideWithValue(DemoSocket()),
        secureStorageProvider.overrideWithValue(DemoStorage()),
        fcmServiceProvider.overrideWithValue(DemoFcm()),
      ],
    );
    addTearDown(container.dispose);
    await container.read(darkPaletteProvider.notifier).load();
    await container.read(authProvider.notifier).tryAutoLogin();

    await tester.pumpWidget(
      UncontrolledProviderScope(container: container, child: const MyApp()),
    );
    await idle(tester, 3000);
    final router = container.read(routerProvider);

    // 1 · chat list
    await binding.takeScreenshot('01_chats');

    // 2 · a conversation with stickers, a photo, a reply and reactions
    // `extra` is the header title, as the chat list passes it.
    router.push('/chat/conversation/$miaChat', extra: 'mia');
    await idle(tester, 3000);
    await binding.takeScreenshot('02_conversation');

    // 3 · the sticker picker
    await tester.tap(find.byTooltip('Stickers'));
    await idle(tester, 1500);
    await binding.takeScreenshot('03_sticker_picker');

    // Switch to the penguin pack for a second look
    await tester.tap(
      find.descendant(
        of: find.byType(StickerPicker),
        matching: find.byType(Image),
      ).at(1),
    );
    await idle(tester, 1000);
    await binding.takeScreenshot('04_sticker_pack_pip');
    Navigator.of(tester.element(find.byType(StickerPicker))).pop();
    await idle(tester, 800);

    // 5 · group chat
    router.pop();
    await idle(tester, 600);
    router.push('/chat/conversation/$groupChat');
    await idle(tester, 3000);
    await binding.takeScreenshot('05_group');

    // 6 · profile
    router.pop();
    await idle(tester, 600);
    router.go('/profile');
    await idle(tester, 2500);
    await binding.takeScreenshot('06_profile');

    // 7 · appearance / themes
    router.push('/settings/appearance');
    await idle(tester, 2000);
    await binding.takeScreenshot('07_appearance');

    // 8 · the same conversation in the light theme
    api.theme = 'light';
    container.invalidate(settingsProvider);
    router.go('/home');
    await idle(tester, 1000);
    router.push('/chat/conversation/$miaChat', extra: 'mia');
    await idle(tester, 3000);
    await binding.takeScreenshot('08_light');
  });
}
