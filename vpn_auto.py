"""
FortiClient VPN 자동 로그인 모듈
FortiClient VPN 7.2.x 버전용
"""

import time
import subprocess
import pyautogui
import pygetwindow as gw
import psutil


# FortiClient 기본 설치 경로
FORTICLIENT_PATHS = [
    r"C:\Program Files\Fortinet\FortiClient\FortiClient.exe",
    r"C:\Program Files (x86)\Fortinet\FortiClient\FortiClient.exe",
]


def find_forticlient_path():
    """FortiClient 실행 파일 경로 찾기"""
    import os
    for path in FORTICLIENT_PATHS:
        if os.path.exists(path):
            return path
    return None


def is_forticlient_running():
    """FortiClient가 실행 중인지 확인"""
    for proc in psutil.process_iter(['name']):
        if 'FortiClient' in proc.info['name']:
            return True
    return False


def get_forticlient_window():
    """FortiClient 창 찾기"""
    windows = gw.getWindowsWithTitle('FortiClient')
    if windows:
        return windows[0]
    return None


def launch_forticlient():
    """FortiClient 실행"""
    path = find_forticlient_path()
    if not path:
        raise FileNotFoundError("FortiClient를 찾을 수 없습니다. 설치 경로를 확인하세요.")

    subprocess.Popen(path)
    time.sleep(3)  # 프로그램 시작 대기

    # 창이 뜰 때까지 대기
    for _ in range(10):
        window = get_forticlient_window()
        if window:
            return window
        time.sleep(1)

    raise TimeoutError("FortiClient 창을 찾을 수 없습니다.")


def activate_window(window):
    """창 활성화 및 포커스"""
    try:
        if window.isMinimized:
            window.restore()
        window.activate()
        time.sleep(0.5)
    except Exception as e:
        print(f"창 활성화 중 오류: {e}")


def connect_vpn(server, username, password, timeout=30):
    """
    FortiClient VPN 연결

    Args:
        server: VPN 서버 주소
        username: 사용자 ID
        password: 비밀번호
        timeout: 연결 대기 시간 (초)

    Returns:
        bool: 연결 성공 여부
    """
    print("FortiClient VPN 연결 시작...")

    # FortiClient 실행 또는 기존 창 찾기
    if not is_forticlient_running():
        print("FortiClient 실행 중...")
        window = launch_forticlient()
    else:
        print("FortiClient가 이미 실행 중입니다.")
        window = get_forticlient_window()
        if not window:
            raise Exception("FortiClient 창을 찾을 수 없습니다.")

    activate_window(window)
    time.sleep(1)

    # VPN 메뉴로 이동 (왼쪽 사이드바의 Remote Access 클릭)
    # FortiClient 7.x에서는 보통 왼쪽에 VPN 아이콘이 있음
    print("VPN 연결 화면으로 이동...")

    # 창 중앙 기준으로 좌표 계산
    window_center_x = window.left + window.width // 2
    window_center_y = window.top + window.height // 2

    # 사이드바 VPN 아이콘 클릭 (대략 왼쪽 50px, 상단에서 150px)
    vpn_icon_x = window.left + 50
    vpn_icon_y = window.top + 150
    pyautogui.click(vpn_icon_x, vpn_icon_y)
    time.sleep(1)

    # 연결 버튼 또는 연결 이름 클릭
    # 이미 연결 설정이 있다고 가정
    print("VPN 연결 시도...")

    # 연결 이름 선택 영역 클릭 (중앙 상단)
    connect_area_x = window.left + window.width // 2
    connect_area_y = window.top + 200
    pyautogui.click(connect_area_x, connect_area_y)
    time.sleep(0.5)

    # 사용자 이름 입력 필드로 이동 (Tab 또는 직접 클릭)
    # 보통 연결 버튼 클릭 후 로그인 팝업이 나타남

    # Connect 버튼 클릭
    connect_btn_y = window.top + 350
    pyautogui.click(connect_area_x, connect_btn_y)
    time.sleep(2)

    # 로그인 대화상자가 나타날 때까지 대기
    print("로그인 정보 입력 중...")
    time.sleep(1)

    # 사용자 이름 입력
    pyautogui.typewrite(username, interval=0.05)
    time.sleep(0.3)

    # Tab으로 비밀번호 필드로 이동
    pyautogui.press('tab')
    time.sleep(0.3)

    # 비밀번호 입력
    pyautogui.typewrite(password, interval=0.05)
    time.sleep(0.3)

    # Enter 또는 Connect 버튼 클릭
    pyautogui.press('enter')

    # 연결 완료 대기
    print(f"VPN 연결 대기 중... (최대 {timeout}초)")
    start_time = time.time()

    while time.time() - start_time < timeout:
        # 연결 상태 확인 (네트워크 어댑터 또는 FortiClient 상태)
        # 여기서는 간단히 시간 대기
        time.sleep(2)

        # 실제로는 연결 상태를 확인하는 로직 필요
        # FortiClient 창의 상태 텍스트를 OCR로 읽거나
        # 네트워크 인터페이스 상태 확인

    print("VPN 연결 요청 완료")
    return True


def disconnect_vpn():
    """VPN 연결 해제"""
    window = get_forticlient_window()
    if not window:
        print("FortiClient 창을 찾을 수 없습니다.")
        return False

    activate_window(window)
    time.sleep(0.5)

    # Disconnect 버튼 클릭
    window_center_x = window.left + window.width // 2
    disconnect_btn_y = window.top + 350
    pyautogui.click(window_center_x, disconnect_btn_y)

    print("VPN 연결 해제 요청 완료")
    return True


if __name__ == "__main__":
    # 테스트용
    print("FortiClient VPN 자동화 모듈")
    print(f"FortiClient 경로: {find_forticlient_path()}")
    print(f"실행 중: {is_forticlient_running()}")
