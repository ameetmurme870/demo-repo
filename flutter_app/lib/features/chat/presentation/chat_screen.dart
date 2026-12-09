import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:image_picker/image_picker.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';
import 'package:speech_to_text/speech_to_text.dart';
import 'package:bizpilot/core/providers/app_providers.dart';
import 'package:bizpilot/core/theme/colors.dart';
import 'package:bizpilot/widgets/biz_widgets.dart';

class _ChatItem {
  _ChatItem({required this.isUser, required this.text});
  final bool isUser;
  final String text;
}

class ChatScreen extends ConsumerStatefulWidget {
  const ChatScreen({super.key});

  @override
  ConsumerState<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends ConsumerState<ChatScreen> {
  final _ctrl = TextEditingController();
  final _stt = SpeechToText();
  final _tts = FlutterTts();
  final _picker = ImagePicker();

  final List<_ChatItem> _messages = [];
  final List<(String, bool)> _steps = [];
  bool _sending = false;
  bool _listening = false;

  Future<void> _send(String text, {String? imagePath}) async {
    if (text.trim().isEmpty && imagePath == null) return;
    setState(() {
      _messages.add(_ChatItem(isUser: true, text: text.isEmpty ? 'Bill photo attached' : text));
      _steps.clear();
      _sending = true;
    });
    _ctrl.clear();

    try {
      final api = ref.read(apiClientProvider);
      await for (final ev in api.streamChat(text, imagePath: imagePath)) {
        if (!mounted) break;
        if (ev.event == 'step') {
          final summary = ev.data['summary']?.toString() ?? 'Working...';
          final done = ev.data['status'] == 'done';
          setState(() => _steps.add((summary, done)));
        } else if (ev.event == 'approval_required') {
          setState(() => _messages.add(
                _ChatItem(
                  isUser: false,
                  text: ev.data['summary']?.toString() ?? 'Needs your approval.',
                ),
              ));
        } else if (ev.event == 'answer') {
          final ans = ev.data['content']?.toString() ?? 'Done.';
          setState(() => _messages.add(_ChatItem(isUser: false, text: ans)));
        }
      }
    } catch (_) {
      if (mounted) {
        setState(() => _messages.add(
              _ChatItem(isUser: false, text: 'AI needs internet. You can still bill manually.'),
            ));
      }
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  Future<void> _toggleMic() async {
    if (_listening) {
      await _stt.stop();
      setState(() => _listening = false);
      return;
    }
    final ok = await _stt.initialize();
    if (!ok) return;
    setState(() => _listening = true);
    await _stt.listen(
      onResult: (res) {
        _ctrl.text = res.recognizedWords;
        if (res.finalResult) {
          setState(() => _listening = false);
        }
      },
    );
  }

  Future<void> _pickPhoto() async {
    final img = await _picker.pickImage(source: ImageSource.camera, maxWidth: 1600, imageQuality: 80);
    if (img != null) {
      await _send('Read items from this bill photo', imagePath: img.path);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        if (_steps.isNotEmpty)
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            child: Row(
              children: _steps
                  .map((s) => Padding(
                        padding: const EdgeInsets.only(right: 6),
                        child: AgentStepChip(label: s.$1, done: s.$2),
                      ))
                  .toList(),
            ),
          ),
        Expanded(
          child: _messages.isEmpty
              ? Center(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      PeacockAiOrb(size: 64, active: _listening),
                      const SizedBox(height: 12),
                      const Text('Ask me to bill, check stock, or summarize sales'),
                    ],
                  ),
                )
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: _messages.length,
                  itemBuilder: (_, i) {
                    final m = _messages[i];
                    return Align(
                      alignment: m.isUser ? Alignment.centerRight : Alignment.centerLeft,
                      child: Container(
                        margin: const EdgeInsets.only(bottom: 10),
                        padding: const EdgeInsets.all(14),
                        decoration: BoxDecoration(
                          color: m.isUser ? BrandColors.plumTint : BrandColors.surface,
                          borderRadius: BorderRadius.circular(16),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Flexible(child: Text(m.text)),
                            if (!m.isUser)
                              IconButton(
                                tooltip: 'Play aloud',
                                onPressed: () => _tts.speak(m.text),
                                icon: const Icon(PhosphorIconsRegular.speakerHigh, size: 18),
                              ),
                          ],
                        ),
                      ),
                    );
                  },
                ),
        ),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.symmetric(horizontal: 12),
          child: Row(
            children: ['Today\'s sales', 'Low stock', 'Bill 5 kg rice'].map((chip) {
              return Padding(
                padding: const EdgeInsets.only(right: 8),
                child: ActionChip(label: Text(chip), onPressed: () => _send(chip)),
              );
            }).toList(),
          ),
        ),
        Padding(
          padding: const EdgeInsets.all(12),
          child: Row(
            children: [
              IconButton(
                tooltip: 'Upload bill photo',
                onPressed: _sending ? null : _pickPhoto,
                icon: const Icon(PhosphorIconsRegular.camera),
              ),
              Expanded(
                child: TextField(
                  controller: _ctrl,
                  decoration: const InputDecoration(hintText: 'Type or speak...'),
                  onSubmitted: (v) => _send(v),
                ),
              ),
              const SizedBox(width: 6),
              IconButton(
                tooltip: 'Voice input',
                onPressed: _toggleMic,
                icon: Icon(
                  _listening ? PhosphorIconsFill.microphoneSlash : PhosphorIconsFill.microphone,
                  color: BrandColors.peacock,
                ),
              ),
              IconButton(
                tooltip: 'Send',
                onPressed: _sending ? null : () => _send(_ctrl.text),
                icon: const Icon(PhosphorIconsFill.paperPlaneRight, color: BrandColors.plum),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
