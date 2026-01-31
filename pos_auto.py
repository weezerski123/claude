"""
웹 POS 자동 로그인 모듈
Selenium 기반 브라우저 자동화
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager


class POSAutoLogin:
    """웹 POS 자동 로그인 클래스"""

    def __init__(self, browser="chrome"):
        """
        Args:
            browser: 사용할 브라우저 ('chrome' 또는 'edge')
        """
        self.browser_type = browser.lower()
        self.driver = None

    def init_browser(self):
        """브라우저 초기화"""
        if self.browser_type == "chrome":
            options = webdriver.ChromeOptions()
            # 자동화 감지 방지
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option("useAutomationExtension", False)
            # 시작 최대화
            options.add_argument("--start-maximized")

            service = ChromeService(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)

        elif self.browser_type == "edge":
            options = webdriver.EdgeOptions()
            options.add_argument("--start-maximized")

            service = EdgeService(EdgeChromiumDriverManager().install())
            self.driver = webdriver.Edge(service=service, options=options)

        else:
            raise ValueError(f"지원하지 않는 브라우저: {self.browser_type}")

        return self.driver

    def login(self, url, username, password, timeout=15):
        """
        POS 웹 포털 로그인

        Args:
            url: POS 웹 포털 URL
            username: 사용자 ID
            password: 비밀번호
            timeout: 페이지 로드 대기 시간 (초)

        Returns:
            bool: 로그인 성공 여부
        """
        if not self.driver:
            self.init_browser()

        print(f"POS 웹 포털 접속 중: {url}")
        self.driver.get(url)

        wait = WebDriverWait(self.driver, timeout)

        try:
            # 일반적인 로그인 폼 요소 찾기
            # 사이트마다 다를 수 있으므로 여러 선택자 시도
            username_selectors = [
                (By.ID, "username"),
                (By.ID, "userId"),
                (By.ID, "user_id"),
                (By.ID, "id"),
                (By.ID, "login_id"),
                (By.NAME, "username"),
                (By.NAME, "userId"),
                (By.NAME, "user_id"),
                (By.NAME, "id"),
                (By.CSS_SELECTOR, "input[type='text']"),
                (By.CSS_SELECTOR, "input[name*='user']"),
                (By.CSS_SELECTOR, "input[name*='id']"),
                (By.CSS_SELECTOR, "input[placeholder*='ID']"),
                (By.CSS_SELECTOR, "input[placeholder*='아이디']"),
            ]

            password_selectors = [
                (By.ID, "password"),
                (By.ID, "passwd"),
                (By.ID, "pw"),
                (By.ID, "userPw"),
                (By.NAME, "password"),
                (By.NAME, "passwd"),
                (By.NAME, "pw"),
                (By.CSS_SELECTOR, "input[type='password']"),
            ]

            login_button_selectors = [
                (By.ID, "loginBtn"),
                (By.ID, "login"),
                (By.ID, "btn_login"),
                (By.CSS_SELECTOR, "button[type='submit']"),
                (By.CSS_SELECTOR, "input[type='submit']"),
                (By.CSS_SELECTOR, "button.login"),
                (By.CSS_SELECTOR, ".login-btn"),
                (By.XPATH, "//button[contains(text(), '로그인')]"),
                (By.XPATH, "//button[contains(text(), 'Login')]"),
                (By.XPATH, "//input[@value='로그인']"),
                (By.XPATH, "//input[@value='Login']"),
            ]

            # 사용자 이름 입력
            username_field = None
            for selector in username_selectors:
                try:
                    username_field = wait.until(
                        EC.presence_of_element_located(selector)
                    )
                    if username_field.is_displayed():
                        break
                except:
                    continue

            if not username_field:
                raise Exception("사용자 이름 입력 필드를 찾을 수 없습니다.")

            print("사용자 이름 입력 중...")
            username_field.clear()
            username_field.send_keys(username)
            time.sleep(0.3)

            # 비밀번호 입력
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = self.driver.find_element(*selector)
                    if password_field.is_displayed():
                        break
                except:
                    continue

            if not password_field:
                raise Exception("비밀번호 입력 필드를 찾을 수 없습니다.")

            print("비밀번호 입력 중...")
            password_field.clear()
            password_field.send_keys(password)
            time.sleep(0.3)

            # 로그인 버튼 클릭
            login_button = None
            for selector in login_button_selectors:
                try:
                    login_button = self.driver.find_element(*selector)
                    if login_button.is_displayed() and login_button.is_enabled():
                        break
                except:
                    continue

            if login_button:
                print("로그인 버튼 클릭...")
                login_button.click()
            else:
                # 버튼을 찾지 못하면 Enter 키로 시도
                print("Enter 키로 로그인 시도...")
                password_field.send_keys(Keys.RETURN)

            time.sleep(3)  # 로그인 처리 대기

            print("POS 로그인 요청 완료")
            return True

        except Exception as e:
            print(f"로그인 중 오류 발생: {e}")
            return False

    def close(self):
        """브라우저 종료"""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def keep_open(self):
        """브라우저를 열어둔 채로 드라이버 연결만 해제"""
        if self.driver:
            self.driver = None


if __name__ == "__main__":
    # 테스트용
    print("POS 웹 자동 로그인 모듈")
    print("사용법: POSAutoLogin('chrome').login(url, username, password)")
