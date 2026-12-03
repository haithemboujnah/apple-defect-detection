import 'package:flutter/material.dart';
import '../core/theme/app_theme.dart';

class UploadCard extends StatelessWidget {
  final VoidCallback onTap;

  const UploadCard({
    super.key,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(18),
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.symmetric(
          vertical: 30,
          horizontal: 20,
        ),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(
            color: AppTheme.primary.withValues(alpha: 0.35),
            width: 1.5,
          ),
        ),
        child: const Column(
          children: [
            Icon(
              Icons.cloud_upload_outlined,
              size: 55,
              color: AppTheme.primary,
            ),
            SizedBox(height: 15),
            Text(
              'Upload an Apple Image',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                fontSize: 17,
              ),
            ),
            SizedBox(height: 8),
            Text(
              'Tap here to select an image',
              style: TextStyle(
                color: AppTheme.textSecondary,
                fontSize: 13,
              ),
            ),
            SizedBox(height: 5),
            Text(
              'JPG • JPEG • PNG',
              style: TextStyle(
                color: AppTheme.textSecondary,
                fontSize: 12,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
