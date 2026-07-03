# Dental Archive Android 설치 안내

## APK 위치

릴리즈 빌드가 끝나면 설치 파일은 아래 경로에 생성됩니다.

```powershell
mobile_viewer\build\app\outputs\flutter-apk\app-release.apk
```

## Android 폰/태블릿에 설치

1. `app-release.apk` 파일을 USB, 메신저, 클라우드, 이메일 등으로 Android 기기에 옮깁니다.
2. 기기에서 APK 파일을 엽니다.
3. "알 수 없는 앱 설치" 권한을 요구하면, 현재 APK를 여는 앱에 설치 권한을 허용합니다.
4. 설치가 끝나면 앱 목록에서 `Dental Archive`를 실행합니다.
5. 처음 실행하면 비밀번호를 설정하고, 데스크톱 Dental Archive에서 내보낸 모바일 데이터 ZIP을 가져옵니다.

## 업데이트 방법

새 버전 APK를 만들었을 때는 같은 방식으로 새 `app-release.apk`를 기기에 옮긴 뒤 설치하면 됩니다.
패키지명과 서명키가 같으면 기존 앱 위에 업데이트되며, 앱 데이터는 유지됩니다.

## 중요한 백업 파일

아래 두 파일은 앞으로 업데이트 APK를 만들 때 필요합니다.

```powershell
mobile_viewer\android\key.properties
mobile_viewer\android\app\dental_archive_release.jks
```

이 둘을 잃어버리면 기존에 설치된 앱 위로 업데이트 설치가 어려워질 수 있으니 따로 백업해 두세요.

## 앱 정보

- 앱 이름: `Dental Archive`
- Android 패키지명: `com.dentalarchive.viewer`
- 설치 파일: `app-release.apk`
