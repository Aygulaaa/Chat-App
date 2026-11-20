// In-memory stand-ins for the backend, used only by the screenshot test.
//
// Nothing here talks to the real server: the API client answers from canned
// JSON (same shapes the Node backend returns), the socket stays silent, and
// avatars / the photo are painted with dart:ui and served from a loopback
// HttpServer inside the app, so CachedNetworkImage and Image.network work
// exactly as they do in production.

import 'dart:async';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/services.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:my_chat_app/core/network/api_client.dart';
import 'package:my_chat_app/core/network/fcm_service.dart';
import 'package:my_chat_app/core/storage/secure_storage.dart';
import 'package:my_chat_app/features/chat/data/datasources/chat_socket_datasource.dart';

// ─── people ──────────────────────────────────────────────────────────────────

const meId = 1, miaId = 2, leoId = 3, noahId = 4, sofiaId = 5;
const miaChat = 11, groupChat = 12, leoChat = 13, sofiaChat = 14;

/// id → (username, bio, avatar sticker, gradient)
const _people = <int, (String, String, String, int, int)>{
  meId: ('teleflow', 'Trying out the new sticker packs ✨', 'blobs/cool', 0xFFCFE3FF, 0xFF9CC3FF),
  miaId: ('mia', 'Sunsets & stickers 🌅', 'mochi/thanks', 0xFFFFE1EA, 0xFFFFB8CB),
  leoId: ('leo', 'Always hungry 🍙', 'mochi/yum', 0xFFFFECCC, 0xFFFFD08A),
  noahId: ('noah', 'Coffee first ☕', 'pip/hello', 0xFFD9F2FF, 0xFF9FD8F5),
  sofiaId: ('sofia', 'Penguin enthusiast 🐧', 'pip/love', 0xFFEFE3FF, 0xFFCDB4FF),
};

class DemoBackend {
  DemoBackend._(this._server);

  final HttpServer _server;
  String get _base => 'http://127.0.0.1:${_server.port}';

  static Future<DemoBackend> start() async {
    final images = <String, Uint8List>{};
    for (final e in _people.entries) {
      images['/avatar/${e.key}.png'] = await _avatar(e.value.$3, e.value.$4, e.value.$5);
    }
    images['/avatar/group.png'] = await _avatar('blobs/party', 0xFFD8F5E3, 0xFF9EE6B8);
    images['/photo/sunset.png'] = await _sunset();

    final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
    server.listen((req) {
      final bytes = images[req.uri.path];
      if (bytes == null) {
        req.response.statusCode = 404;
      } else {
        req.response.headers.contentType = ContentType('image', 'png');
        req.response.add(bytes);
      }
      req.response.close();
    });
    return DemoBackend._(server);
  }

  Future<void> close() => _server.close(force: true);

  // ─── JSON the fake API serves ──────────────────────────────────────────────

  final _now = DateTime.now();
  String _ago(int minutes) =>
      _now.subtract(Duration(minutes: minutes)).toUtc().toIso8601String();

  /// Presence comes from the socket (see [DemoSocket]), not from this JSON.
  Map<String, dynamic> user(int id, {bool online = false}) {
    final p = _people[id]!;
    return {
      'id': id,
      'username': p.$1,
      'bio': p.$2,
      'avatar': '$_base/avatar/$id.png',
      'lastSeen': _ago(id * 7),
    };
  }

  int _seq = 100;
  Map<String, dynamic> _msg(
    int chat,
    int from,
    String text, {
    required int ago,
    bool read = true,
    String? type,
    String? url,
    Map<String, dynamic>? replyTo,
    List<Map<String, dynamic>> reactions = const [],
  }) => {
    'id': _seq++,
    'chatId': chat,
    'senderId': from,
    'text': text,
    'fileType': ?type,
    'fileUrl': ?url,
    if (type == 'image') 'originalName': 'sunset.png',
    if (type == 'image') 'mimeType': 'image/png',
    'createdAt': _ago(ago),
    'deliveredAt': _ago(ago),
    'readAt': read ? _ago(ago) : null,
    'replyTo': ?replyTo,
    'reactions': reactions,
  };

  late final Map<int, List<Map<String, dynamic>>> messages = () {
    final photo = _msg(miaChat, miaId, '', ago: 30, type: 'image', url: '$_base/photo/sunset.png',
        reactions: [{'userId': meId, 'emoji': '❤️'}]);
    final mia = [
      photo,
      _msg(miaChat, miaId, "Sunset from yesterday's hike 🌄", ago: 29),
      _msg(miaChat, meId, "Wow. We're going together next time!", ago: 20,
          replyTo: {'id': photo['id'], 'senderId': miaId, 'senderName': 'mia', 'type': 'image'},
          reactions: [{'userId': miaId, 'emoji': '🔥'}]),
      _msg(miaChat, miaId, 'Also — Teleflow has stickers now 👀', ago: 6),
      _msg(miaChat, miaId, '[sticker:mochi/hi]', ago: 5),
      _msg(miaChat, meId, '[sticker:pip/love]', ago: 4),
      _msg(miaChat, meId, "Okay that's adorable 😭", ago: 3),
      _msg(miaChat, miaId, '[sticker:mochi/yay]', ago: 2, read: false),
    ];
    final group = [
      _msg(groupChat, meId, "Okay team, who's bringing what? 🎒", ago: 60),
      _msg(groupChat, leoId, 'Snacks. Obviously.', ago: 58),
      _msg(groupChat, noahId, "I'll bring the coffee ☕", ago: 55),
      _msg(groupChat, noahId, '[sticker:pip/coffee]', ago: 54),
      _msg(groupChat, miaId, "Saturday 9am at the station — don't be late!", ago: 40),
      _msg(groupChat, leoId, '[sticker:blobs/cool]', ago: 38),
      _msg(groupChat, meId, '[sticker:mochi/yay]', ago: 30),
      _msg(groupChat, noahId, "Can't wait 🙌", ago: 6, read: false),
    ];
    final leo = [
      _msg(leoChat, meId, 'Lunch tomorrow?', ago: 190),
      _msg(leoChat, leoId, "Only if it's ramen 🍜", ago: 185),
      _msg(leoChat, leoId, '[sticker:mochi/yum]', ago: 184),
    ];
    final sofia = [
      _msg(sofiaChat, sofiaId, 'Is Pip the penguin available as a plushie yet? 🐧', ago: 1500),
      _msg(sofiaChat, meId, "Haha not yet, but I'm sending him everywhere", ago: 1490),
      _msg(sofiaChat, meId, '[sticker:pip/party]', ago: 1489),
    ];
    // The server returns newest first.
    return {
      miaChat: mia.reversed.toList(),
      groupChat: group.reversed.toList(),
      leoChat: leo.reversed.toList(),
      sofiaChat: sofia.reversed.toList(),
    };
  }();

  Map<String, dynamic> chat(int id) {
    final last = messages[id]!.first;
    switch (id) {
      case groupChat:
        return {
          'id': id,
          'type': 'group',
          'name': 'Weekend Trip ⛺',
          'avatar': '$_base/avatar/group.png',
          'createdBy': meId,
          'unreadCount': 1,
          'lastMessage': last,
          'participants': [user(meId), user(miaId, online: true), user(leoId), user(noahId, online: true)],
        };
      default:
        final other = {miaChat: miaId, leoChat: leoId, sofiaChat: sofiaId}[id]!;
        return {
          'id': id,
          'type': 'private',
          'unreadCount': id == miaChat ? 1 : 0,
          'lastMessage': last,
          'participants': [user(meId), user(other, online: other == miaId)],
        };
    }
  }

  List<Map<String, dynamic>> get chats => [miaChat, groupChat, leoChat, sofiaChat].map(chat).toList();

  List<Map<String, dynamic>> get contacts => [miaId, leoId, noahId, sofiaId]
      .map((id) => {...user(id), 'status': 'active', 'isContact': true, 'isBlocked': false})
      .toList();

  // ─── images ────────────────────────────────────────────────────────────────

  static Future<Uint8List> _avatar(String sticker, int c1, int c2) async {
    const size = 768.0;
    final data = await rootBundle.load('assets/stickers/$sticker.png');
    final codec = await ui.instantiateImageCodec(data.buffer.asUint8List());
    final img = (await codec.getNextFrame()).image;

    final rec = ui.PictureRecorder();
    final c = ui.Canvas(rec);
    c.drawRect(
      const ui.Rect.fromLTWH(0, 0, size, size),
      ui.Paint()
        ..shader = ui.Gradient.linear(ui.Offset.zero, const ui.Offset(size, size), [ui.Color(c1), ui.Color(c2)]),
    );
    c.drawImageRect(
      img,
      ui.Rect.fromLTWH(0, 0, img.width.toDouble(), img.height.toDouble()),
      const ui.Rect.fromLTWH(72, 102, 624, 624),
      ui.Paint()..filterQuality = ui.FilterQuality.high,
    );
    return _png(rec, size.toInt(), size.toInt());
  }

  /// An original illustrated sunset over mountains and a lake.
  static Future<Uint8List> _sunset() async {
    const w = 900.0, h = 675.0;
    final rec = ui.PictureRecorder();
    final c = ui.Canvas(rec);
    c.drawRect(
      const ui.Rect.fromLTWH(0, 0, w, h),
      ui.Paint()
        ..shader = ui.Gradient.linear(ui.Offset.zero, const ui.Offset(0, h), const [
          ui.Color(0xFF2B2D6E), ui.Color(0xFFC2547A), ui.Color(0xFFFF9A5A), ui.Color(0xFFFFD27A),
        ], const [0, .45, .75, 1]),
    );
    c.drawCircle(const ui.Offset(570, 390), 150,
        ui.Paint()..shader = ui.Gradient.radial(const ui.Offset(570, 390), 150,
            const [ui.Color(0xFFFFF6D5), ui.Color(0x00FFD27A)]));
    c.drawCircle(const ui.Offset(570, 390), 52, ui.Paint()..color = const ui.Color(0xFFFFF3CF));

    ui.Path ridge(List<double> ys, double base) {
      final p = ui.Path()..moveTo(0, base);
      for (var i = 0; i < ys.length; i++) {
        p.lineTo(w * i / (ys.length - 1), ys[i]);
      }
      return p
        ..lineTo(w, h)
        ..lineTo(0, h)
        ..close();
    }

    c.drawPath(ridge([420, 315, 375, 250, 390, 308, 405, 285, 390], 420), ui.Paint()..color = const ui.Color(0xFF6B3F6E));
    c.drawPath(ridge([458, 375, 435, 352, 450, 375, 450, 390, 420], 458), ui.Paint()..color = const ui.Color(0xFF4A2F5C));
    c.drawRect(
      const ui.Rect.fromLTWH(0, 480, w, h - 480),
      ui.Paint()
        ..shader = ui.Gradient.linear(const ui.Offset(0, 480), const ui.Offset(0, h),
            const [ui.Color(0xFFFFB070), ui.Color(0xFF3A2F63)]),
    );
    final glint = ui.Paint()..color = const ui.Color(0x8CFFF3CF);
    for (final (y, half) in [(500.0, 46.0), (522.0, 30.0), (542.0, 18.0)]) {
      c.drawRRect(ui.RRect.fromLTRBR(570 - half, y, 570 + half, y + 5, const ui.Radius.circular(3)), glint);
    }
    final pine = ui.Paint()..color = const ui.Color(0xFF1E1733);
    for (final (x, top, half) in [(80.0, 520.0, 40.0), (140.0, 490.0, 46.0), (820.0, 515.0, 38.0), (865.0, 540.0, 34.0)]) {
      c.drawPath(ui.Path()..moveTo(x - half, h)..lineTo(x, top)..lineTo(x + half, h)..close(), pine);
    }
    return _png(rec, w.toInt(), h.toInt());
  }

  static Future<Uint8List> _png(ui.PictureRecorder rec, int w, int h) async {
    final image = await rec.endRecording().toImage(w, h);
    final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
    return bytes!.buffer.asUint8List();
  }
}

// ─── fakes wired in through Riverpod overrides ───────────────────────────────

class DemoApiClient extends ApiClient {
  DemoApiClient(this.demo);

  final DemoBackend demo;

  /// 'dark' or 'light' — what GET /settings reports.
  String theme = 'dark';

  static final _messages = RegExp(r'/api/chats/(\d+)/messages');
  static final _chat = RegExp(r'/api/chats/(\d+)$');
  static final _user = RegExp(r'/api/users/user/(\d+)');

  @override
  Future<dynamic> get(String path) async {
    // Real responses never arrive in the same microtask; some notifiers (e.g.
    // contacts: cache first, then server) rely on that ordering.
    await Future<void>.delayed(const Duration(milliseconds: 150));
    final p = path.split('?').first;
    if (p.endsWith('/api/auth/me') || p.endsWith('/api/users/me')) return demo.user(meId, online: true);
    if (p.endsWith('/api/chats')) return demo.chats;
    if (p.endsWith('/api/contacts')) return demo.contacts;
    if (p.endsWith('/api/contacts/blocked')) return <dynamic>[];
    if (p.endsWith('/api/settings')) {
      return {'userId': meId, 'theme': theme, 'notificationsEnabled': true, 'hideLastSeen': false, 'hideReadReceipts': false};
    }
    if (p.endsWith('/api/auth/sessions')) return {'sessions': <dynamic>[]};
    final m = _messages.firstMatch(p);
    if (m != null) {
      // One page is the whole demo history — later pages are empty.
      if (path.contains('before=')) return <dynamic>[];
      return demo.messages[int.parse(m.group(1)!)] ?? <dynamic>[];
    }
    final c = _chat.firstMatch(p);
    if (c != null) return demo.chat(int.parse(c.group(1)!));
    final u = _user.firstMatch(p);
    if (u != null) return demo.user(int.parse(u.group(1)!));
    return <String, dynamic>{};
  }

  @override
  Future<dynamic> post(String path, Map<String, dynamic>? body) async => <String, dynamic>{};
  @override
  Future<dynamic> postPublic(String path, Map<String, dynamic>? body) async => <String, dynamic>{};
  @override
  Future<dynamic> patch(String path, Map<String, dynamic>? body) async => <String, dynamic>{};
  @override
  Future<dynamic> put(String path, Map<String, dynamic>? body) async => <String, dynamic>{};
  @override
  Future<dynamic> delete(String path) async => <String, dynamic>{};
}

class DemoSocket implements ChatSocketDatasource {
  int? _active;
  bool _foreground = true;

  @override
  void connect(String token) {}
  @override
  void disconnect() {}
  @override
  void requestOnlineUsers() {}
  @override
  Future<void> joinChat(int chatId) async {}
  @override
  void setActiveChat(int? chatId) => _active = chatId;
  @override
  int? get activeChatId => _active;
  @override
  void setAppForeground(bool foreground) => _foreground = foreground;
  @override
  bool get appInForeground => _foreground;
  @override
  Future<void> sendMessage(dynamic message) async {}
  @override
  Future<void> sendTypingEvent(int chatId, bool isTyping, int userId) async {}
  @override
  Future<void> markChatAsRead(int chatId) async {}
  @override
  Future<void> leaveChat(int chatId) async {}
  @override
  void emitMessageReceived(int messageId) {}

  @override
  Stream<List<int>> onInitialOnlineUsers() => Stream.value(const [miaId, noahId]);
  @override
  Stream<Map<String, dynamic>> onMessage() => const Stream.empty();
  @override
  Stream<Map<String, dynamic>> onUserTyping() => const Stream.empty();
  @override
  Stream<Map<String, dynamic>> onUserStatusChanged() => const Stream.empty();
  @override
  Stream<Map<String, dynamic>> onMessagesRead() => const Stream.empty();
  @override
  Stream<Map<String, dynamic>> onChatRead() => const Stream.empty();
  @override
  Stream<Map<String, dynamic>> onMessagesDelivered() => const Stream.empty();
  @override
  Stream<int> onGroupDeleted() => const Stream.empty();
  @override
  Stream<Map<String, dynamic>> onMessageDeleted() => const Stream.empty();
  @override
  Stream<Map<String, dynamic>> onMessageReaction() => const Stream.empty();
  @override
  Stream<void> onSessionsUpdated() => const Stream.empty();
  @override
  Stream<void> onSessionRevoked() => const Stream.empty();
}

class DemoStorage extends SecureStorageService {
  DemoStorage() : super(const FlutterSecureStorage());

  @override
  Future<String?> getToken() async => 'demo-session';
  @override
  Future<void> saveToken(String token) async {}
  @override
  Future<void> deleteToken() async {}
  @override
  Future<void> clearAll() async {}
}

/// Push is irrelevant for screenshots (and would raise iOS permission alerts).
class DemoFcm implements FcmService {
  @override
  Future<void> initialize({required Function(Map<String, dynamic> data) onNotificationTap}) async {}
  @override
  Future<String?> getToken() async => null;
  @override
  Stream<String> get onTokenRefresh => const Stream.empty();
  @override
  Future<void> cancelChatNotifications(int chatId) async {}
  @override
  dynamic noSuchMethod(Invocation invocation) => Future<void>.value();
}
