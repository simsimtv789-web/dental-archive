import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:dental_archive_viewer/main.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('shows password setup screen', (WidgetTester tester) async {
    SharedPreferences.setMockInitialValues({});

    await tester.pumpWidget(const DentalArchiveViewerApp());
    await tester.pumpAndSettle();

    expect(find.text('비밀번호 설정'), findsOneWidget);
    expect(find.text('설정하고 시작'), findsOneWidget);
  });
}
