
import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../models/prediction_model.dart';

class HistoryService {
  static const String _key = 'apple_inspection_history';

  Future<void> savePrediction(PredictionModel prediction) async {
    final prefs = await SharedPreferences.getInstance();

    final history = await getHistory();

    history.insert(0, {
      'fruit': 'Apple',
      'label': prediction.label,
      'is_defective': prediction.isDefective,
      'borderline': prediction.borderline,
      'score': prediction.score,
      'threshold': prediction.threshold,
      'processed_image': prediction.processedImage,
      'heatmap': prediction.heatmap,
      'overlay': prediction.overlay,
      'date': DateTime.now().toIso8601String(),
    });

    await prefs.setString(_key, jsonEncode(history));
  }

  Future<List<Map<String, dynamic>>> getHistory() async {
    final prefs = await SharedPreferences.getInstance();

    final stored = prefs.getString(_key);

    if (stored == null) return [];

    final decoded = jsonDecode(stored) as List;

    return decoded
        .map((item) => Map<String, dynamic>.from(item))
        .toList();
  }

  Future<void> clearHistory() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_key);
  }
}
