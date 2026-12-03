
import 'dart:io';

import 'package:flutter/material.dart';

import '../core/theme/app_theme.dart';
import '../models/prediction_model.dart';
import 'dart:typed_data';

class ResultScreen extends StatelessWidget {
  final File image;
  final PredictionModel prediction;

  const ResultScreen({
    super.key,
    required this.image,
    required this.prediction,
  });

  @override
  Widget build(BuildContext context) {
    final bool defective = prediction.isDefective;
    final Color statusColor =
    defective ? AppTheme.danger : AppTheme.primary;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Inspection Results'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Prediction status
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(22),
              decoration: BoxDecoration(
                color: statusColor.withValues(alpha: 0.08),
                borderRadius: BorderRadius.circular(18),
              ),
              child: Column(
                children: [
                  Icon(
                    defective
                        ? Icons.warning_rounded
                        : Icons.check_circle_rounded,
                    color: statusColor,
                    size: 55,
                  ),
                  const SizedBox(height: 12),
                  Text(
                    prediction.label.toUpperCase(),
                    style: TextStyle(
                      color: statusColor,
                      fontWeight: FontWeight.bold,
                      fontSize: 23,
                    ),
                  ),
                  const SizedBox(height: 6),
                  const Text(
                    'Apple · PatchCore inspection',
                    style: TextStyle(
                      color: AppTheme.textSecondary,
                    ),
                  ),
                  if (prediction.borderline) ...[
                    const SizedBox(height: 12),
                    const Text(
                      'Borderline result: interpret with caution.',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        color: Colors.orange,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ],
              ),
            ),

            const SizedBox(height: 25),

            // Anomaly score
            const Text(
              'Anomaly Score',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 18,
              ),
            ),
            const SizedBox(height: 12),

            Container(
              padding: const EdgeInsets.all(18),
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(
                  color: const Color(0xFFE8EDF3),
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    prediction.score.toStringAsFixed(4),
                    style: const TextStyle(
                      fontSize: 30,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 10),
                  LinearProgressIndicator(
                    value: prediction.score.clamp(0.0, 1.0).toDouble(),
                    minHeight: 9,
                    borderRadius: BorderRadius.circular(10),
                    backgroundColor: Colors.grey.shade200,
                    color: statusColor,
                  ),
                  const SizedBox(height: 12),
                  Text(
                    'Calibrated threshold: ${prediction.threshold.toStringAsFixed(4)}',
                    style: const TextStyle(
                      color: AppTheme.textSecondary,
                      fontSize: 13,
                    ),
                  ),
                  const SizedBox(height: 5),
                  const Text(
                    'Anomaly score is not a probability.',
                    style: TextStyle(
                      color: AppTheme.textSecondary,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 25),

            // Original image
            const Text(
              'Original Image',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 18,
              ),
            ),
            const SizedBox(height: 12),
            _localImage(image),

            const SizedBox(height: 25),

            // Processed image
            const Text(
              'Processed Apple',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 18,
              ),
            ),
            const SizedBox(height: 12),
            _memoryImage(
              prediction.processedImageBytes,
              'Unable to display processed image',
            ),

            const SizedBox(height: 25),

            // Heatmap
            const Text(
              'Anomaly Heatmap',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 18,
              ),
            ),
            const SizedBox(height: 8),
            const Text(
              'Highlights regions with higher anomaly scores.',
              style: TextStyle(
                color: AppTheme.textSecondary,
                fontSize: 13,
              ),
            ),
            const SizedBox(height: 12),
            _memoryImage(
              prediction.heatmapBytes,
              'Unable to display heatmap',
            ),

            const SizedBox(height: 25),

            // Overlay
            const Text(
              'Detection Overlay',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 18,
              ),
            ),
            const SizedBox(height: 8),
            const Text(
              'Heatmap combined with the processed apple image.',
              style: TextStyle(
                color: AppTheme.textSecondary,
                fontSize: 13,
              ),
            ),
            const SizedBox(height: 12),
            _memoryImage(
              prediction.overlayBytes,
              'Unable to display overlay',
            ),

            const SizedBox(height: 25),

            // New inspection
            SizedBox(
              width: double.infinity,
              child: FilledButton.icon(
                onPressed: () => Navigator.pop(context),
                icon: const Icon(Icons.refresh),
                label: const Text('New Inspection'),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _localImage(File file) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(16),
      child: Image.file(
        file,
        width: double.infinity,
        height: 240,
        fit: BoxFit.contain,
      ),
    );
  }

  Widget _memoryImage(Uint8List bytes, String errorMessage) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(16),
      child: Image.memory(
        bytes,
        width: double.infinity,
        height: 240,
        fit: BoxFit.contain,
        errorBuilder: (context, error, stackTrace) {
          return Container(
            height: 240,
            alignment: Alignment.center,
            color: Colors.grey.shade100,
            child: Text(errorMessage),
          );
        },
      ),
    );
  }
}
