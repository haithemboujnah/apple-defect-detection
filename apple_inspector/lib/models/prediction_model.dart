
import 'dart:convert';
import 'dart:typed_data';

class PredictionModel {
  final String label;
  final bool borderline;
  final double score;
  final double threshold;
  final String processedImage;
  final String heatmap;
  final String overlay;

  PredictionModel({
    required this.label,
    required this.borderline,
    required this.score,
    required this.threshold,
    required this.processedImage,
    required this.heatmap,
    required this.overlay,
  });

  bool get isDefective => label == 'defective';

  Uint8List get processedImageBytes =>
      base64Decode(processedImage);

  Uint8List get heatmapBytes =>
      base64Decode(heatmap);

  Uint8List get overlayBytes =>
      base64Decode(overlay);

  factory PredictionModel.fromJson(Map<String, dynamic> json) {
    return PredictionModel(
      label: json['label'] as String,
      borderline: json['borderline'] as bool,
      score: (json['score'] as num).toDouble(),
      threshold: (json['threshold'] as num).toDouble(),
      processedImage: json['processed_image'] as String,
      heatmap: json['heatmap'] as String,
      overlay: json['overlay'] as String,
    );
  }
}
