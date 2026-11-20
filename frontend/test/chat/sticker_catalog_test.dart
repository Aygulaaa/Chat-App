import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:my_chat_app/features/chat/domain/entities/message.dart';
import 'package:my_chat_app/features/chat/domain/stickers/sticker_catalog.dart';

void main() {
  Message text(String body) => Message(
        id: 1,
        chatId: 1,
        senderId: 1,
        text: body,
        createdAt: DateTime(2026),
      );

  group('StickerCatalog.fromText', () {
    test('recognises a known token', () {
      final s = StickerCatalog.fromText('[sticker:mochi/hi]');
      expect(s, isNotNull);
      expect(s!.asset, 'assets/stickers/mochi/hi.png');
    });

    test('ignores ordinary text, unknown packs and tokens inside sentences', () {
      expect(StickerCatalog.fromText('hello'), isNull);
      expect(StickerCatalog.fromText('[sticker:nope/hi]'), isNull);
      expect(StickerCatalog.fromText('look [sticker:mochi/hi]'), isNull);
      expect(StickerCatalog.fromText(null), isNull);
    });

    test('token round-trips for every sticker', () {
      for (final pack in StickerCatalog.packs) {
        for (final s in pack.stickers) {
          expect(StickerCatalog.fromText(s.token), s);
        }
      }
    });

    test('every sticker has its image bundled', () {
      for (final pack in StickerCatalog.packs) {
        for (final s in pack.stickers) {
          expect(File(s.asset).existsSync(), isTrue, reason: s.asset);
        }
      }
    });
  });

  group('Message previews', () {
    test('a sticker message reads as "Sticker" in the chat list and replies', () {
      final m = text('[sticker:pip/party]');
      expect(m.isSticker, isTrue);
      expect(m.preview, '🥳 Sticker');
      expect(ReplyPreview.fromMessage(m).summary, '🥳 Sticker');
    });

    test('plain text is untouched', () {
      final m = text('hi there');
      expect(m.isSticker, isFalse);
      expect(m.preview, 'hi there');
    });
  });
}
