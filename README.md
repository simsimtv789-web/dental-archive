# Dental Archive

오프라인 윈도우 PC에서 실행하는 개인 치과 지식 저장소 예제입니다. Python, SQLite, CustomTkinter만으로 시작할 수 있게 구성했습니다.

## 설치

Python이 설치되어 있다면 PowerShell 또는 명령 프롬프트에서 아래 명령을 실행하세요.

```powershell
python -m pip install -r requirements.txt
```

직접 설치하려면 아래처럼 실행해도 됩니다.

```powershell
python -m pip install customtkinter pillow reportlab python-docx
```

## 실행

```powershell
python app.py
```

## 실행파일 만들기

PowerShell에서 프로젝트 폴더로 이동한 뒤 아래 명령을 실행하세요.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

또는 아래 배치 파일을 더블클릭해도 됩니다.

```text
build_exe.bat
```

빌드가 끝나면 실행파일은 아래 위치에 생성됩니다.

```text
dist\DentalArchive\DentalArchive.exe
```

빌드 스크립트는 실행파일 생성 후 자동으로 `qa_check.ps1`과 `qa_core_flow.ps1`을 실행해서 산출물, CustomTkinter 테마 포함 여부, 핵심 저장/수정/첨부/검색/내보내기/백업 흐름을 점검합니다. 성공하면 바탕화면에 `Dental Archive` 바로가기도 생성합니다.

이미 필요한 라이브러리를 설치했다면 다음처럼 설치 과정을 건너뛸 수 있습니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall
```

`python` 명령이 인식되지 않는 PC에서는 Python 실행 파일 경로를 직접 지정할 수 있습니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -PythonPath "C:\Users\사용자이름\AppData\Local\Programs\Python\Python314\python.exe"
```

자동 점검이나 바로가기 생성을 건너뛰고 싶을 때는 아래 옵션을 사용할 수 있습니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall -SkipAutoCheck
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall -SkipCoreFlowQa
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall -NoDesktopShortcut
```

## 업데이트 방법

소스 코드를 수정한 뒤에는 실행 중인 `DentalArchive.exe`를 닫고 빌드 명령을 다시 실행하면 exe에 최신 기능이 반영됩니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall
```

기존 DB와 첨부 파일은 기본적으로 `C:\Dental_Archive`에 저장되므로 exe를 다시 빌드해도 유지됩니다. exe 옆의 `dental_archive_settings.json`도 빌드 중 임시 보관했다가 새 `dist\DentalArchive` 폴더에 다시 복원됩니다.

`customtkinter ... blue.json` 오류가 뜨면 이전 빌드에 테마 파일이 빠진 상태입니다. 최신 `DentalArchive.spec`와 `build_exe.ps1`로 다시 빌드하면 됩니다.

`dist` 폴더 삭제 중 `Access denied`, `_imaging...pyd` 잠김 오류가 뜨면 아래 순서로 처리하세요.

1. 실행 중인 Dental Archive 앱을 닫습니다.
2. 파일 탐색기에서 `dist` 또는 `build` 폴더를 열어둔 창과 미리보기 패널을 닫습니다.
3. 자동 종료 옵션을 붙여 다시 빌드합니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall -ForceCloseRunningApp
```

그래도 같은 `.pyd` 파일이 잠겨 있으면 Windows가 파일 핸들을 오래 붙잡은 상태일 수 있으니 재부팅 후 다시 빌드하세요.

## 설치형 배포 만들기

`dist\DentalArchive` 폴더째 옮기는 대신 `setup.exe` 형태로 배포하려면 아래 명령을 실행하세요.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_installer.ps1 -SkipInstall
```

이미 최신 `dist\DentalArchive` 빌드가 있다면 exe 빌드를 건너뛰고 설치 파일만 다시 만들 수 있습니다.

```powershell
powershell -ExecutionPolicy Bypass -File .\build_installer.ps1 -SkipExeBuild
```

생성된 설치 파일은 아래 폴더에 저장됩니다.

```text
installer\output\DentalArchive_Setup_YYYY.MM.DD.HHMM.exe
```

새 PC에서는 이 `DentalArchive_Setup_...exe`를 실행하면 현재 사용자 계정에 설치됩니다.

- 설치 위치: `%LOCALAPPDATA%\Programs\DentalArchive`
- 바탕화면 바로가기: `Dental Archive`
- 시작 메뉴: `Dental Archive`
- 앱 제거: Windows 앱 목록 또는 시작 메뉴의 `Dental Archive 제거`

설치 파일에는 프로그램만 들어 있습니다. 기존 PC의 기록까지 새 PC로 옮기려면 `C:\Dental_Archive` 폴더 전체 또는 앱에서 만든 백업 ZIP도 함께 옮겨야 합니다.

제거할 때 개인 데이터 폴더 `C:\Dental_Archive`는 기본적으로 삭제하지 않습니다. 데이터까지 직접 지우고 싶을 때만 설치 폴더의 `uninstall_dental_archive.ps1`을 `-RemoveData` 옵션과 함께 실행하세요.

## 다른 PC로 데이터 옮기기

앱 안에서 `설정 > PC 이전`을 열면 이전 패키지를 만들거나 가져올 수 있습니다.

기존 PC에서:

1. `설정 > PC 이전`을 엽니다.
2. `이전 패키지 만들기`를 누릅니다.
3. 생성된 `DentalArchive_Transfer_YYYYMMDD_HHMMSS.zip` 파일을 USB, 외장하드, NAS 등으로 옮깁니다.

새 PC에서:

1. `DentalArchive_Setup_...exe`로 앱을 설치합니다.
2. 앱을 실행하고 `설정 > PC 이전`을 엽니다.
3. `패키지 가져오기`를 누르고 이전 PC에서 만든 ZIP을 선택합니다.

가져오기 전 현재 PC의 상태는 `바탕화면\Archive_Backup\pre_migration_import_...zip`으로 먼저 안전 보관됩니다. 이전 패키지에는 DB, 이미지, 첨부 파일, 내보내기 폴더, 설정 참고 파일이 포함됩니다.

## 폰/태블릿 보기 전용 앱

서버 없이 모바일에서 기록을 읽기만 하려면 데스크탑 앱에서 모바일 보기용 패키지를 내보냅니다.

1. 데스크탑 앱에서 `설정 > 도구 > 모바일 내보내기`를 누릅니다.
2. `DentalArchive_Mobile_YYYYMMDD_HHMMSS.zip` 파일을 저장합니다.
3. 파일을 iPhone, iPad, Android 폰/태블릿으로 옮깁니다.
4. Flutter 기반 모바일 앱 `mobile_viewer`에서 ZIP 파일을 가져옵니다.

모바일 앱은 카테고리별 보기, 제목/태그/본문 검색, 학습 단계 필터, 최근 본 항목, 첨부 이미지 확대/넘기기, PDF/문서 열기, 비밀번호 잠금을 목표로 합니다. 모바일에서는 기록 수정이나 첨부 추가를 하지 않는 읽기 전용 구조입니다.

## 앱 아이콘

앱 아이콘은 치아 모양의 `assets\app_icon.ico`를 사용합니다. exe 아이콘, 앱 창 아이콘, 바탕화면/시작 메뉴 바로가기, 설치 파일 아이콘에 같은 아이콘이 적용됩니다.

아이콘 이미지를 다시 생성하려면 아래 명령을 실행한 뒤 exe와 설치 파일을 다시 빌드하세요.

```powershell
python tools\generate_app_icon.py
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1 -SkipInstall
powershell -ExecutionPolicy Bypass -File .\build_installer.ps1 -SkipExeBuild
```

## 브랜드와 앱 정보

- 최종 앱 이름: `Dental Archive`
- 현재 앱 버전: `1.0.0`
- 릴리즈 날짜: `2026-06-23`
- 앱 설명: 치과 임상 지식을 위한 오프라인 개인 아카이브

앱 안에서는 `설정 > 앱 정보`에서 About 화면과 업데이트 기록을 열 수 있습니다. About 화면에는 앱 이름, 버전, 릴리즈 날짜, DB 위치, 첨부 폴더, 내보내기 폴더가 표시됩니다.

## 비밀번호 잠금

앱을 처음 실행하면 개인 기록 보호를 위한 비밀번호를 설정합니다. 이후 앱 실행 시 비밀번호 입력 화면이 먼저 뜨고, 설정한 시간 동안 사용하지 않으면 자동으로 잠깁니다.

- `설정 > 보안`에서 비밀번호 변경 또는 비밀번호 잠금 끄기를 실행할 수 있습니다.
- `설정 > 자동 잠금 시간`에서 미사용 자동 잠금 시간을 분 단위로 설정합니다. `0`으로 저장하면 자동 잠금만 꺼집니다.
- 비밀번호는 평문으로 저장하지 않고 SQLite DB 안에 해시로 저장합니다.
- 비밀번호를 잊으면 앱에서 복구할 수 없으므로, 본인이 기억할 수 있는 비밀번호로 설정하세요.

## 저장 위치

- SQLite DB: `C:\Dental_Archive\dental_archive.db`
- 첨부 이미지: `C:\Dental_Archive\Images`
- 새 첨부 파일: `C:\Dental_Archive\Attachments`
- 내보내기 파일: `C:\Dental_Archive\Exports`
- 백업 ZIP: `바탕화면\Archive_Backup\backup_YYYYMMDD.zip`
- 설정 파일: 앱 파일 옆 `dental_archive_settings.json`

상단 `설정` 버튼에서 SQLite DB 저장 위치, 첨부 파일 저장 폴더, 자동 백업 주기, 자동 임시저장 간격, 자동 잠금 시간을 변경할 수 있습니다.

## 현재 포함된 기능

- 임상증례 입력: 분류, 제목, 하나의 내용 칸, 템플릿 섹션, 태그
- 임상증례 기본 하위 분류: 소치, 보존, 보철, 교정, 외과, 내과, 치주, 영상
- 모든 마스터 카테고리의 하위 카테고리 앱 내 추가, 이름 변경, 삭제 가능
- 마스터 카테고리 앱 내 추가, 이름 변경, 삭제 가능
- 기본 마스터 카테고리: 임상증례, 전신질환, 병원경영
- 전신질환 입력: 하위 카테고리, 제목, 내용
- 병원경영 입력: 하위 카테고리, 제목, 내용
- 새 마스터 카테고리는 제목, 내용 방식의 지식 기록 탭으로 자동 생성
- 학습 단계 표시: 작성중, 공부중, 체화 완료
- 학습 단계별 모아보기: 전체, 작성중, 공부중, 체화 완료 필터
- 학습 현황 대시보드: 작성중, 공부중, 체화 완료 개수와 비율 표시
- 월별 작성량 통계: 최근 12개월 작성 개수 표시
- 오래 안 본 항목 복습 리스트: 30일 이상 미확인 항목 모아보기
- 체화 완료 전환 기록: 학습 단계가 체화 완료로 바뀐 기록 저장
- 카테고리, 하위 카테고리, 태그, 학습 단계 조합 필터
- 정렬: 최근 수정순, 최근 생성순, 제목순
- 중요 표시: 항목별 즐겨찾기/중요 표시 가능
- 중요 항목만 모아보기 가능
- 최근 본 항목 목록 표시
- 태그 입력: 쉼표로 여러 태그 입력 가능
- 태그 검색: 검색창에서 태그명으로도 항목 검색 가능
- 태그 관리 화면: 전체 태그 목록과 태그별 항목 수 확인
- 태그 클릭 필터: 태그 관리 화면에서 태그를 눌러 해당 태그 항목만 보기
- 태그 이름 변경 및 삭제 가능
- 일부 항목만 입력해도 저장 가능
- 저장된 항목 수정 가능
- 입력 템플릿: 임플란트 증례, 근관치료, 지식 노트 기본 템플릿 제공
- 현재 입력 내용을 새 템플릿으로 저장 가능
- 템플릿 관리 창에서 임상증례/지식 기록 템플릿 직접 등록, 수정, 삭제, 복제 가능
- 자주 쓰는 문구 선택 삽입, 직접 등록, 수정, 삭제, 순서 변경 가능
- 자동 임시저장: 기본 30초마다 입력 내용, 선택 대기 첨부 파일, 본문 이미지 토큰 저장
- 자동 임시저장 간격 설정 가능
- 앱 실행 시 비밀번호 잠금, 미사용 자동 잠금, 비밀번호 변경/잠금 끄기 가능
- 기록 화면에서 다른 페이지로 이동할 때 미저장 작성 내용 임시저장 여부 확인
- 자동 백업 주기 설정 가능
- 앱 종료 시 자동 백업 주기가 지난 경우 종료 전 백업 실행
- 백업 목록 창에서 생성된 백업 ZIP 확인 및 선택 복원 가능
- 복원 전 현재 상태를 자동으로 안전 백업
- 자동 백업 실패 시 알림 표시
- 점검 화면에서 DB, 저장 폴더, 내보내기 폴더, 백업 폴더 쓰기 가능 여부 확인
- 점검 화면에서 DB 스냅샷 가능 여부와 최근 정상 백업 상태 확인
- 점검 화면에서 문제 항목별 해결 안내 표시
- 임시저장 수동 저장, 불러오기, 삭제 가능
- 지식 기록 제목 자동 생성 가능
- 저장된 항목 삭제 시 휴지통으로 이동
- 휴지통에서 삭제 항목 복원 가능
- 휴지통에서 영구 삭제 가능
- 기록 중 사진/파일 첨부 가능
- 임상증례 본문 중간에 이미지 삽입 가능
- 첨부 파일: 사진, PDF, 문서, 엑셀, 기타 파일을 첨부 파일 저장 폴더로 복사하고 DB에는 경로만 저장
- 첨부 파일 종류별 필터: 전체, 이미지, PDF, 문서, 기타
- 첨부 파일별 메모/캡션 작성 가능
- 첨부 이미지 더블클릭 확대 보기
- 이미지 확대 보기에서 이전/다음 이동 가능
- 이미지 확대 보기에서 90도 회전 가능
- 이미지 확대 보기에서 빨간 선 마킹 후 편집본 저장 가능
- 일반 첨부 파일 더블클릭 열기
- 상세 화면에서 첨부 파일 삭제 가능
- 임상증례 수정 시 본문에서 지운 이미지 자동 정리
- 오른쪽 작업 영역 분리: 기록 화면, 상세 화면
- 상세 화면 메타 영역: 제목, 카테고리, 하위 카테고리, 학습 단계, 작성일, 수정일, 태그 표시
- 임상증례 입력 화면은 하나의 내용 칸으로 기록하고, 템플릿 섹션을 사용하면 환자 CC, 진단명, 치료 계획, 기타로 나누어 저장 가능
- 상세 화면 본문 이미지 크기 선택: 작게, 보통, 크게
- 상세 화면에서 본문 삽입 이미지와 일반 첨부 파일 개수 구분 표시
- 저장 항목을 다시 열 때 상세 본문 스크롤 위치 기억
- 앱 시작 시 메인 대시보드 표시: 기록하기, 학습현황, 기록현황, 최근 본 항목, 복습 필요 항목
- 상단 기록하기 버튼으로 입력 화면 바로 이동
- 앱 이름 `Dental Archive`, 버전 표시, About 화면, 업데이트 기록 화면 제공
- 임상증례 제목 입력 및 카테고리별 저장 목록에 제목 표시
- 설정, 템플릿 관리, 카테고리 관리 창을 밝은 미니멀 톤으로 정리
- 상단 버튼 간소화: 휴지통, 백업, 복원, 점검, 태그 관리, 내보내기는 설정 화면의 도구 영역에서 실행
- 왼쪽 저장 목록은 현재 등록된 마스터 카테고리별 표시
- 각 마스터 카테고리 목록은 현재 등록된 하위 카테고리별 표시
- 왼쪽 마스터 카테고리와 하위 카테고리 접기/펼치기 가능
- 검색: 임상증례, 전신질환, 병원경영, 사용자 추가 카테고리 전체 검색
- SQLite FTS 기반 빠른 본문 검색, FTS 불가 시 확장 LIKE 검색으로 자동 대체
- 첨부 파일명, 첨부 캡션, 이미지 캡션까지 검색 대상 포함
- 검색 결과 목록과 상세 본문에서 검색어 하이라이트 표시
- 검색 결과에서 매칭된 필드와 미리보기 문장 표시
- 최근 검색어 버튼 표시 및 재검색 가능
- 검색 결과 개수와 현재 필터 상태 요약 표시
- 검색어, 카테고리, 하위 카테고리, 태그, 학습 단계, 중요 표시, 정렬 조건 저장/불러오기 가능
- 선택 항목 PDF 저장 가능
- 선택 항목 인쇄 가능
- 카테고리별 PDF, Markdown, Word 내보내기 가능
- 내보내기 보고서에 첨부 이미지 포함
- 백업: DB, 이미지 폴더, 첨부 파일 폴더를 ZIP으로 압축
- 복원: 백업 ZIP에서 DB, 이미지 폴더, 첨부 파일 폴더 복원
- 복원 전 현재 상태 자동 안전 백업
- 설정 화면: DB 저장 위치, 첨부 파일 저장 폴더, 자동 백업 주기, 자동 임시저장 간격, 자동 잠금 시간 변경
- 설정 화면 도구: 휴지통, 백업하기, 복원하기, PC 이전, 모바일 내보내기, 점검, 태그 관리, 내보내기 실행
- 모바일 보기용 ZIP 패키지 생성: DB, 이미지, 첨부 파일, 모바일 manifest, 파일 인덱스 포함
- 자동 백업: 설정한 일수가 지나면 바탕화면 `Archive_Backup` 폴더에 자동 백업 생성
- 점검 및 복구 화면: DB 무결성, 누락 파일, 고아 파일, 중복 파일 검사
- 누락 파일 다시 지정: 새 파일을 선택해 archive 폴더로 복사하고 DB 경로 갱신
- 고아 파일 개별 삭제 및 중복 파일 폴더 열기 지원
- PyInstaller 기반 Windows 실행파일 빌드 스크립트 제공

## 다음 확장 아이디어

- DB 파일 자체 암호화 또는 사용자 프로필 분리
