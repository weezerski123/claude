# VPN + POS 자동 로그인 프로그램

FortiClient VPN 연결 및 웹 POS 포털 로그인을 자동화하는 Python 프로그램입니다.

## 요구사항

- Windows 10 / 11
- Python 3.8 이상
- FortiClient VPN 7.x
- Chrome 또는 Edge 브라우저

## 설치 방법

### 1. Python 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 설정 파일 생성

`config_template.json`을 `config.json`으로 복사하고 실제 정보를 입력하세요:

```bash
copy config_template.json config.json
```

`config.json` 파일을 열어 다음 정보를 수정:

```json
{
    "vpn": {
        "server": "실제 VPN 서버 주소",
        "username": "VPN 사용자 ID",
        "password": "VPN 비밀번호"
    },
    "pos": {
        "url": "https://pos.example.com",
        "username": "POS 사용자 ID",
        "password": "POS 비밀번호",
        "browser": "chrome"
    }
}
```

## 사용 방법

### 메뉴 모드 (기본)

```bash
python main.py
```

다음 메뉴 중 선택:
1. 전체 자동 실행 (VPN + POS)
2. VPN만 연결
3. POS만 로그인
4. VPN 연결 해제

### 전체 자동 실행

```bash
python main.py --auto
```

## 파일 구조

```
├── main.py              # 메인 실행 파일
├── vpn_auto.py          # FortiClient VPN 자동화 모듈
├── pos_auto.py          # 웹 POS 로그인 자동화 모듈
├── config.json          # 설정 파일 (직접 생성 필요)
├── config_template.json # 설정 파일 템플릿
├── requirements.txt     # 필요 패키지 목록
└── README.md
```

## 주의사항

- `config.json` 파일에는 비밀번호가 포함되어 있으므로 절대 공유하지 마세요
- `.gitignore`에 `config.json`이 포함되어 있어 Git에 커밋되지 않습니다
- FortiClient 창의 위치나 크기에 따라 자동화가 실패할 수 있습니다
- POS 웹사이트의 로그인 폼 구조가 다르면 `pos_auto.py`의 선택자를 수정해야 할 수 있습니다

## 문제 해결

### VPN 연결이 안 되는 경우
- FortiClient가 정상적으로 설치되어 있는지 확인
- FortiClient 창이 최소화되어 있지 않은지 확인
- 화면 해상도 변경 시 좌표 조정 필요

### POS 로그인이 안 되는 경우
- Chrome/Edge 브라우저가 설치되어 있는지 확인
- POS URL이 정확한지 확인
- 로그인 폼의 ID/Name 속성이 다를 경우 `pos_auto.py`의 선택자 수정 필요
