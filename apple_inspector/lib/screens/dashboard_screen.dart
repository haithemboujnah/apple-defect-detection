
import 'package:flutter/material.dart';

import '../core/theme/app_theme.dart';
import '../services/history_service.dart';
import '../widgets/stat_card.dart';
import '../widgets/upload_card.dart';
import 'inspection_screen.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final HistoryService _historyService = HistoryService();

  int total = 0;
  int healthy = 0;
  int defective = 0;

  @override
  void initState() {
    super.initState();
    _loadStatistics();
  }

  Future<void> _loadStatistics() async {
    final history = await _historyService.getHistory();

    if (!mounted) return;

    setState(() {
      total = history.length;
      healthy = history.where(
            (item) => item['is_defective'] == false,
      ).length;
      defective = history.where(
            (item) => item['is_defective'] == true,
      ).length;
    });
  }

  Future<void> _openInspection() async {
    await Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => const InspectionScreen(),
      ),
    );

    _loadStatistics();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Row(
          children: [
            Icon(Icons.apple, color: AppTheme.primary, size: 30),
            SizedBox(width: 10),
            Text(
              'Apple Inspector',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
          ],
        ),
      ),
      body: RefreshIndicator(
        onRefresh: _loadStatistics,
        child: SingleChildScrollView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Dashboard',
                style: TextStyle(
                  fontSize: 28,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 6),
              const Text(
                'Intelligent Apple Quality Inspection',
                style: TextStyle(
                  color: AppTheme.textSecondary,
                ),
              ),
              const SizedBox(height: 25),

              Row(
                children: [
                  Expanded(
                    child: StatCard(
                      title: 'Total Inspections',
                      value: '$total',
                      icon: Icons.analytics_outlined,
                      color: Colors.blue,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: StatCard(
                      title: 'Healthy Apples',
                      value: '$healthy',
                      icon: Icons.check_circle_outline,
                      color: AppTheme.primary,
                    ),
                  ),
                ],
              ),

              const SizedBox(height: 12),

              Row(
                children: [
                  Expanded(
                    child: StatCard(
                      title: 'Defective Apples',
                      value: '$defective',
                      icon: Icons.warning_amber_rounded,
                      color: AppTheme.danger,
                    ),
                  ),
                  const SizedBox(width: 12),
                  const Expanded(
                    child: StatCard(
                      title: 'AI Model',
                      value: 'PatchCore',
                      icon: Icons.psychology_outlined,
                      color: Colors.purple,
                    ),
                  ),
                ],
              ),

              const SizedBox(height: 30),

              const Text(
                'New Inspection',
                style: TextStyle(
                  fontSize: 20,
                  fontWeight: FontWeight.bold,
                ),
              ),

              const SizedBox(height: 15),

              UploadCard(onTap: _openInspection),

              const SizedBox(height: 25),

              Container(
                padding: const EdgeInsets.all(18),
                decoration: BoxDecoration(
                  color: AppTheme.primary.withValues(alpha: 0.07),
                  borderRadius: BorderRadius.circular(16),
                ),
                child: const Row(
                  children: [
                    Icon(
                      Icons.memory,
                      color: AppTheme.primary,
                      size: 30,
                    ),
                    SizedBox(width: 14),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'AI Engine: PatchCore',
                            style: TextStyle(
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          SizedBox(height: 4),
                          Text(
                            'Unsupervised visual anomaly detection',
                            style: TextStyle(
                              fontSize: 12,
                              color: AppTheme.textSecondary,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
