import 'dart:async';
import 'dart:convert';
import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:bizpilot/core/config/app_config.dart';

class AgentSseEvent {
  AgentSseEvent({required this.event, required this.data});
  final String event;
  final Map<String, dynamic> data;
}

/// Centralized HTTP & SSE client with secure JWT token storage.
class ApiClient {
  ApiClient()
      : _storage = const FlutterSecureStorage(),
        dio = Dio(
          BaseOptions(
            baseUrl: AppConfig.apiBaseUrl,
            connectTimeout: const Duration(seconds: 10),
            receiveTimeout: const Duration(seconds: 30),
          ),
        ) {
    dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await _storage.read(key: 'access_token');
          if (token != null && token.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          handler.next(options);
        },
      ),
    );
  }

  final Dio dio;
  final FlutterSecureStorage _storage;

  Future<void> saveToken(String token) => _storage.write(key: 'access_token', value: token);
  Future<void> clearToken() => _storage.delete(key: 'access_token');
  Future<String?> readToken() => _storage.read(key: 'access_token');

  /// Stream SSE events from POST /api/v1/chat.
  Stream<AgentSseEvent> streamChat(String message, {String? imagePath}) async* {
    final form = FormData.fromMap({
      'message': message,
      if (imagePath != null) 'file': await MultipartFile.fromFile(imagePath),
    });
    final response = await dio.post<ResponseBody>(
      '/chat',
      data: form,
      options: Options(responseType: ResponseType.stream),
    );
    final stream = response.data?.stream;
    if (stream == null) return;

    var currentEvent = 'message';
    await for (final line in utf8.decoder.bind(stream).transform(const LineSplitter())) {
      if (line.startsWith('event:')) {
        currentEvent = line.substring(6).trim();
      } else if (line.startsWith('data:')) {
        final raw = line.substring(5).trim();
        if (raw.isNotEmpty) {
          yield AgentSseEvent(
            event: currentEvent,
            data: jsonDecode(raw) as Map<String, dynamic>,
          );
        }
      }
    }
  }
}
