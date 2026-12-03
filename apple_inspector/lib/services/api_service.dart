
import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;

import '../core/constants/app_constants.dart';
import '../models/prediction_model.dart';

class ApiService {
  Future<PredictionModel> predictApple(File image) async {
    final uri = Uri.parse(
      '${AppConstants.baseUrl}${AppConstants.predictEndpoint}',
    );

    final request = http.MultipartRequest('POST', uri);

    request.files.add(
      await http.MultipartFile.fromPath('file', image.path),
    );

    final streamedResponse = await request.send().timeout(
      const Duration(seconds: 120),
    );

    final response = await http.Response.fromStream(streamedResponse);

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return PredictionModel.fromJson(data);
    }

    throw Exception(
      'API Error ${response.statusCode}: ${response.body}',
    );
  }
}
