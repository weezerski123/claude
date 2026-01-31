"""
VPN + POS 자동 로그인 프로그램
FortiClient VPN 연결 후 웹 POS 자동 로그인
"""

import os
import sys
import json
import time
from vpn_auto import connect_vpn, is_forticlient_running, disconnect_vpn
from pos_auto import POSAutoLogin


CONFIG_FILE = "config.json"
CONFIG_TEMPLATE = "config_template.json"


def load_config():
    """설정 파일 로드"""
    config_path = os.path.join(os.path.dirname(__file__), CONFIG_FILE)
    template_path = os.path.join(os.path.dirname(__file__), CONFIG_TEMPLATE)

    if not os.path.exists(config_path):
        print("=" * 50)
        print("설정 파일(config.json)이 없습니다!")
        print("=" * 50)
        print()
        print("다음 단계를 따라주세요:")
        print(f"1. '{CONFIG_TEMPLATE}' 파일을 '{CONFIG_FILE}'로 복사")
        print("2. config.json 파일을 열어 실제 정보 입력:")
        print("   - VPN 서버 주소")
        print("   - VPN 사용자 ID / 비밀번호")
        print("   - POS 웹 포털 URL")
        print("   - POS 사용자 ID / 비밀번호")
        print()

        # 템플릿 복사 여부 확인
        if os.path.exists(template_path):
            response = input("config_template.json을 config.json으로 복사할까요? (y/n): ")
            if response.lower() == 'y':
                import shutil
                shutil.copy(template_path, config_path)
                print()
                print(f"'{CONFIG_FILE}' 파일이 생성되었습니다.")
                print("파일을 수정한 후 프로그램을 다시 실행하세요.")

        sys.exit(1)

    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def print_banner():
    """프로그램 배너 출력"""
    print()
    print("=" * 50)
    print("  VPN + POS 자동 로그인 프로그램")
    print("=" * 50)
    print()


def main():
    """메인 실행 함수"""
    print_banner()

    # 설정 로드
    print("[1/4] 설정 파일 로드 중...")
    config = load_config()

    vpn_config = config.get('vpn', {})
    pos_config = config.get('pos', {})
    settings = config.get('settings', {})

    vpn_timeout = settings.get('vpn_connect_timeout', 30)
    pos_timeout = settings.get('pos_load_timeout', 15)

    print("      설정 로드 완료")
    print()

    # VPN 연결
    print("[2/4] FortiClient VPN 연결 중...")
    try:
        success = connect_vpn(
            server=vpn_config.get('server', ''),
            username=vpn_config.get('username', ''),
            password=vpn_config.get('password', ''),
            timeout=vpn_timeout
        )
        if success:
            print("      VPN 연결 요청 완료")
        else:
            print("      VPN 연결 실패")
            sys.exit(1)
    except Exception as e:
        print(f"      VPN 연결 오류: {e}")
        sys.exit(1)

    print()

    # VPN 연결 안정화 대기
    print("[3/4] VPN 연결 안정화 대기 중...")
    time.sleep(5)
    print("      연결 안정화 완료")
    print()

    # POS 로그인
    print("[4/4] POS 웹 포털 로그인 중...")
    pos = POSAutoLogin(browser=pos_config.get('browser', 'chrome'))

    try:
        success = pos.login(
            url=pos_config.get('url', ''),
            username=pos_config.get('username', ''),
            password=pos_config.get('password', ''),
            timeout=pos_timeout
        )
        if success:
            print("      POS 로그인 요청 완료")
        else:
            print("      POS 로그인 실패")

        # 브라우저는 열어둔 채로 유지
        pos.keep_open()

    except Exception as e:
        print(f"      POS 로그인 오류: {e}")
        pos.close()
        sys.exit(1)

    print()
    print("=" * 50)
    print("  모든 작업이 완료되었습니다!")
    print("=" * 50)
    print()
    print("브라우저 창은 열린 상태로 유지됩니다.")
    print("프로그램을 종료하려면 Enter 키를 누르세요...")
    input()


def menu():
    """메뉴 기반 실행"""
    print_banner()

    print("메뉴를 선택하세요:")
    print()
    print("  1. 전체 자동 실행 (VPN + POS)")
    print("  2. VPN만 연결")
    print("  3. POS만 로그인 (VPN 연결된 상태)")
    print("  4. VPN 연결 해제")
    print("  0. 종료")
    print()

    choice = input("선택: ").strip()

    if choice == '1':
        main()
    elif choice == '2':
        config = load_config()
        vpn_config = config.get('vpn', {})
        settings = config.get('settings', {})
        connect_vpn(
            server=vpn_config.get('server', ''),
            username=vpn_config.get('username', ''),
            password=vpn_config.get('password', ''),
            timeout=settings.get('vpn_connect_timeout', 30)
        )
    elif choice == '3':
        config = load_config()
        pos_config = config.get('pos', {})
        settings = config.get('settings', {})
        pos = POSAutoLogin(browser=pos_config.get('browser', 'chrome'))
        pos.login(
            url=pos_config.get('url', ''),
            username=pos_config.get('username', ''),
            password=pos_config.get('password', ''),
            timeout=settings.get('pos_load_timeout', 15)
        )
        pos.keep_open()
        print("브라우저 창은 열린 상태로 유지됩니다.")
        input("Enter 키를 누르면 종료됩니다...")
    elif choice == '4':
        disconnect_vpn()
    elif choice == '0':
        print("프로그램을 종료합니다.")
        sys.exit(0)
    else:
        print("잘못된 선택입니다.")


if __name__ == "__main__":
    # 명령줄 인자 처리
    if len(sys.argv) > 1:
        if sys.argv[1] == '--auto':
            # 자동 실행 모드
            main()
        elif sys.argv[1] == '--menu':
            # 메뉴 모드
            menu()
        else:
            print("사용법:")
            print("  python main.py          - 메뉴 모드")
            print("  python main.py --auto   - 전체 자동 실행")
            print("  python main.py --menu   - 메뉴 모드")
    else:
        # 기본: 메뉴 모드
        menu()
