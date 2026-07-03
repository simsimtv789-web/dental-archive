# Dental Archive Viewer

`Dental Archive Viewer`는 Windows 데스크탑용 Dental Archive에서 내보낸 모바일 보기 패키지 ZIP을 폰/태블릿에서 읽기 전용으로 보는 Flutter 앱입니다.

데스크탑 앱은 작성, 수정, 백업, 내보내기를 담당하고 모바일 앱은 검색과 열람에 집중합니다. 서버 없이 파일을 직접 가져오는 구조입니다.

## 1단계 정리 내용

- 한국어 UI 문구 정리
- 비밀번호 잠금 첫 화면 정리
- 폰/태블릿 반응형 레이아웃 정리
- 카테고리, 검색, 학습 단계 필터 화면 정리
- 최근 본 항목 표시
- 기록 상세 보기 화면 정리
- 첨부 이미지 확대/넘기기 화면 정리
- 모바일 보기 ZIP 가져오기 흐름 유지

## 사용 흐름

1. Windows 데스크탑 앱에서 `설정 > 도구 > 모바일 보기 패키지 생성`을 실행합니다.
2. 생성된 `DentalArchive_Mobile_YYYYMMDD_HHMMSS.zip` 파일을 폰이나 태블릿으로 옮깁니다.
3. 모바일 앱에서 우측 상단의 가져오기 버튼을 눌러 ZIP 파일을 선택합니다.
4. 앱 안에서 카테고리별 기록, 검색, 학습 단계 필터, 최근 본 항목, 첨부 이미지를 확인합니다.

## 개발 환경

현재 이 폴더에는 Flutter 소스와 의존성 설정만 있습니다. 실제 Android/iOS 빌드를 하려면 Flutter SDK가 설치된 PC가 필요합니다.

```powershell
flutter --version
```

Flutter가 설치된 환경에서 다음 명령으로 플랫폼 프로젝트를 생성합니다.

```powershell
cd mobile_viewer
flutter create . --platforms=android,ios
flutter pub get
flutter run
```

Android APK 생성:

```powershell
flutter build apk --release
```

iPhone/iPad 빌드는 macOS, Xcode, Apple Developer 계정이 필요합니다.

## 주의사항

- 이 앱은 보기 전용입니다. 모바일에서 기록 수정이나 첨부 추가는 하지 않습니다.
- 서버 동기화가 없으므로 데스크탑 데이터가 바뀌면 모바일 패키지를 다시 만들어 가져와야 합니다.
- 모바일 앱의 비밀번호는 이 기기 안에서만 쓰는 별도 비밀번호입니다.
