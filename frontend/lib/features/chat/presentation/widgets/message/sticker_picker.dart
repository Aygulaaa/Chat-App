import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:my_chat_app/core/theme/theme_ext.dart';
import 'package:my_chat_app/features/chat/domain/stickers/sticker_catalog.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Recently sent stickers, newest first, kept on this device.
class RecentStickers {
  RecentStickers._();

  static const _key = 'recent_stickers';
  static const _max = 16;

  static Future<List<Sticker>> load() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final keys = prefs.getStringList(_key) ?? const [];
      return keys.map(StickerCatalog.byKey).whereType<Sticker>().toList();
    } catch (_) {
      return const [];
    }
  }

  static Future<void> add(Sticker sticker) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final key = '${sticker.pack}/${sticker.id}';
      final keys = [...(prefs.getStringList(_key) ?? const <String>[])]
        ..remove(key)
        ..insert(0, key);
      await prefs.setStringList(_key, keys.take(_max).toList());
    } catch (_) {
      // Recents are a convenience — never block sending on them.
    }
  }
}

/// Opens the sticker sheet; resolves to the sticker the user tapped.
Future<Sticker?> showStickerPicker(BuildContext context) async {
  final recent = await RecentStickers.load();
  if (!context.mounted) return null;
  return showModalBottomSheet<Sticker>(
    context: context,
    useRootNavigator: true,
    isScrollControlled: true,
    showDragHandle: true,
    backgroundColor: context.modalBg,
    shape: const RoundedRectangleBorder(
      borderRadius: BorderRadius.vertical(top: Radius.circular(22)),
    ),
    builder: (_) => StickerPicker(recent: recent),
  );
}

class StickerPicker extends StatefulWidget {
  final List<Sticker> recent;

  const StickerPicker({super.key, this.recent = const []});

  @override
  State<StickerPicker> createState() => _StickerPickerState();
}

class _StickerPickerState extends State<StickerPicker> {
  late int _tab = widget.recent.isEmpty ? 1 : 0;

  List<Sticker> get _visible => _tab == 0
      ? widget.recent
      : StickerCatalog.packs[_tab - 1].stickers;

  String get _title =>
      _tab == 0 ? 'Recent' : StickerCatalog.packs[_tab - 1].title;

  @override
  Widget build(BuildContext context) {
    final height = MediaQuery.sizeOf(context).height * 0.48;

    return SafeArea(
      top: false,
      child: SizedBox(
        height: height,
        child: Column(
          children: [
            SizedBox(
              height: 48,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 12),
                children: [
                  if (widget.recent.isNotEmpty)
                    _TabButton(
                      selected: _tab == 0,
                      onTap: () => setState(() => _tab = 0),
                      child: Icon(
                        Icons.access_time_rounded,
                        size: 24,
                        color: _tab == 0
                            ? context.primaryColor
                            : context.textTertiary,
                      ),
                    ),
                  for (var i = 0; i < StickerCatalog.packs.length; i++)
                    _TabButton(
                      selected: _tab == i + 1,
                      onTap: () => setState(() => _tab = i + 1),
                      child: Image.asset(
                        StickerCatalog.packs[i].cover.asset,
                        width: 32,
                        height: 32,
                      ),
                    ),
                ],
              ),
            ),
            Divider(height: 1, thickness: 0.5, color: context.glassEdge),
            Padding(
              padding: const EdgeInsets.fromLTRB(18, 12, 18, 4),
              child: Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  _title.toUpperCase(),
                  style: TextStyle(
                    color: context.textTertiary,
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    letterSpacing: 0.4,
                  ),
                ),
              ),
            ),
            Expanded(
              child: GridView.builder(
                padding: const EdgeInsets.fromLTRB(10, 4, 10, 12),
                gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: 4,
                  mainAxisSpacing: 4,
                  crossAxisSpacing: 4,
                ),
                itemCount: _visible.length,
                itemBuilder: (context, index) {
                  final sticker = _visible[index];
                  return _StickerCell(
                    sticker: sticker,
                    onTap: () {
                      HapticFeedback.selectionClick();
                      Navigator.of(context).pop(sticker);
                    },
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _TabButton extends StatelessWidget {
  final bool selected;
  final VoidCallback onTap;
  final Widget child;

  const _TabButton({
    required this.selected,
    required this.onTap,
    required this.child,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 3, vertical: 4),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(12),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 160),
          width: 44,
          alignment: Alignment.center,
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(12),
            color: selected
                ? context.primaryColor.withValues(alpha: 0.14)
                : Colors.transparent,
          ),
          child: child,
        ),
      ),
    );
  }
}

class _StickerCell extends StatefulWidget {
  final Sticker sticker;
  final VoidCallback onTap;

  const _StickerCell({required this.sticker, required this.onTap});

  @override
  State<_StickerCell> createState() => _StickerCellState();
}

class _StickerCellState extends State<_StickerCell> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      button: true,
      label: '${widget.sticker.emoji} sticker',
      child: GestureDetector(
        onTapDown: (_) => setState(() => _pressed = true),
        onTapCancel: () => setState(() => _pressed = false),
        onTapUp: (_) => setState(() => _pressed = false),
        onTap: widget.onTap,
        child: AnimatedScale(
          scale: _pressed ? 0.88 : 1,
          duration: const Duration(milliseconds: 110),
          child: Padding(
            padding: const EdgeInsets.all(6),
            child: Image.asset(widget.sticker.asset, fit: BoxFit.contain),
          ),
        ),
      ),
    );
  }
}
