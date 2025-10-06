import ssl
import codecs
import time
import os
from typing import List
from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.support.select import Select
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.keys import Keys

# Bỏ qua kiểm tra SSL (nếu cần)
ssl._create_default_https_context = ssl._create_unverified_context

class Browser:

    def __init__(self, proxy=None, user_agent=None, headless_model=False,
                 detach=False, debug=False, disable_image=False,
                 profile_path=None,profile_directory=None, extensions=None, w_height=0, w_width=0, chromedriver_path=None):
        chrome_options =ChromeOptions()
        #chrome_options.add_argument('--no-sandbox')
        #chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        #chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument("--disable-popup-blocking")
        # optional
        chrome_options.add_argument('--disable-dev-shm-usage')
        # Thêm tùy chọn để tắt Enhanced ad privacy
        chrome_options.add_argument('--disable-features=PrivacySandboxSettings4')
        #chrome_options.add_argument('--log-level=OFF')
        if headless_model:
            
            chrome_options.add_argument('--headless')        
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument(f"--window-size={w_width},{w_height}")
        if proxy:
            chrome_options.add_argument('--proxy-server=%s' % proxy)
        if user_agent:
            chrome_options.add_argument('user-agent=%s' % user_agent)
        if profile_directory:
            chrome_options.add_argument('--profile-directory=%s' % profile_directory)    
        if profile_path:
            chrome_options.add_argument('--user-data-dir=%s' % profile_path)
        if debug:
            chrome_options.add_argument('--auto-open-devtools-for-tabs')
        if extensions:
            if type(extensions) == list:
                for extension in extensions:
                    chrome_options.add_extension(extension)
            else:
                chrome_options.add_extension(extensions)
        #chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        #chrome_options.add_experimental_option('useAutomationExtension', False)
        prefs = {"profile.default_content_setting_values.notifications": 2}
        if disable_image:
            prefs['profile.managed_default_content_settings.images'] = 2
        chrome_options.add_experimental_option("prefs", prefs)
        if detach:
            chrome_options.add_experimental_option('detach', True)

         # ⚡ ChromeDriver cố định offline
        if chromedriver_path:
            chromedriver_path = os.path.abspath(chromedriver_path)
            if not os.path.exists(chromedriver_path):
                raise FileNotFoundError(f"chromedriver not found: {chromedriver_path}")
            service = Service(executable_path=chromedriver_path)
            self.client = webdriver.Chrome(service=service, options=chrome_options)
        else:
            # nếu chromedriver đã được thêm vào PATH của hệ thống
            self.client = webdriver.Chrome(options=chrome_options)

        self.actions = ActionChains(self.client)

        #self.client = webdriver.Chrome(ChromeDriverManager().install(),chrome_options=chrome_options) 
        #update fix lỗi 
        #self.client = webdriver.Chrome(ChromeDriverManager(version="116.0.5845.111").install())
        #chrome_driver_path = "C:\\Users\\Admin\\.wdm\\drivers\\chromedriver\\win32\\116.0.5845.96\\chromedriver-win32\\chromedriver.exe"
        #self.client = webdriver.Chrome(executable_path=chrome_driver_path,chrome_options=chrome_options)
        # self.client = Chrome(options=chrome_options)                           
        # self.actions = ActionChains(self.client)

        if w_width > 0 and w_height > 0:
            self.client.set_window_size(w_width, w_height)

        if extensions:
            time.sleep(5)

    def get(self, url, cookies=None):
        self.client.get(url)
        if cookies:
            for cookie in cookies:
                self.client.add_cookie(cookie)

    def wait(self, timeout):
        return WebDriverWait(self.client, timeout)

    def open_new_tab(self, url=None, target=None):
        if target:
            self.exec_script(f'window.open("","{target}");')
        else:
            self.exec_script(f'window.open("");')
        time.sleep(2)
        self.switch_to_last_window()
        time.sleep(2)
        if url:
            self.client.get(url)
            time.sleep(2)

    def get_window_handles(self) -> List[str]:
        return self.client.window_handles

    def get_current_window_handles(self):
        return self.client.current_window_handle

    def switch_to_window(self, index, close=False):
        if close:
            self.client.close()
        if type(index) == str:
            self.client.switch_to.window(index)
        else:
            self.client.switch_to.window(self.client.window_handles[index])

    def switch_to_iframe(self, iframe):
        self.client.switch_to.frame(iframe)

    def switch_to_default(self):
        self.client.switch_to.default_content()

    def switch_to_last_window(self, close=False):
        if close:
            self.client.close()
        self.client.switch_to.window(self.client.window_handles[len(self.client.window_handles) - 1])

    def close_all_windows(self):
        if len(self.client.window_handles) < 1:
            return False

        for _i in range(1, len(self.client.window_handles)):
            self.switch_to_window(_i)
            self.client.close()

        self.switch_to_window(0)
        return True

    def save_page_source(self, path):
        f = codecs.open(path, "w", "utf−8")
        f.write(self.client.page_source)

    def save_page_screenshot(self, path):
        self.client.save_screenshot(path)

    def cookie(self, name=None):
        if not name:
            return self.client.get_cookies()
        return self.client.get_cookie(name)

    def cookies_str(self):
        cookies = self.cookie()
        return ';'.join(['{}={}'.format(cookie['name'], cookie['value']) for cookie in cookies])

    def exec_script(self, script, element=None):
        return self.client.execute_script(script, element)

    def exec_async_script(self, script, element=None):
        return self.client.execute_async_script(script, element)

    def user_agent(self):
        return self.exec_script('return navigator.userAgent;')

    def is_current_url(self, url):
        return url in self.client.current_url

    def page_has_loaded(self):
        page_state = self.exec_script('return document.readyState;')
        return page_state == 'complete'

    def find_text_page(self, keyword):
        try:
            result = keyword in self.client.page_source
            return result
        except Exception as ex:
            # print(ex)
            pass
        return False

    def find_elements(self, by, value, parent=None):
        try:
            if parent:
                if value.startswith('//'):
                    value = f'.{value}'
                return parent.find_elements(by=by, value=value)
            else:
                return self.client.find_elements(by=by, value=value)
        except:
            return []

    def find_element(self, by, value, equal=None, contains=None, parent=None):
        elements = self.find_elements(by=by, value=value, parent=parent)
        if len(elements) > 0:
            for element in elements:
                if contains and contains in element.text:
                    return element
                if not equal or element.text.strip() == equal:
                    return element
            if not contains and not equal:
                return elements[0]
        return None

    def click_element(self, by, value, timeout=6, equal=None, contains=None, parent=None):
        try:
            time.sleep(0.7)
            if timeout > 0:
                self.wait(timeout).until(EC.element_to_be_clickable((by, value)))
            element = self.find_element(by=by, value=value, equal=equal, contains=contains, parent=parent)
            if element:
                element.click()
                return True
        except:
            pass
        return False

    def click_by_xpath(self, value, timeout=6, equal=None, contains=None, parent=None):
        return self.click_element(by=By.XPATH, value=value, timeout=timeout, equal=equal,
                                  contains=contains, parent=parent)

    def click_by_id(self, value, timeout=6, parent=None):
        return self.click_element(by=By.ID, value=value, timeout=timeout, parent=parent)

    def click_by_name(self, value, timeout=6, parent=None):
        return self.click_element(by=By.NAME, value=value, timeout=timeout, parent=parent)

    def click_by_css(self, value, timeout=6, parent=None):
        return self.click_element(by=By.CSS_SELECTOR, value=value, timeout=timeout, parent=parent)

    def get_elements(self, by, value, timeout=6, parent=None):
        try:
            time.sleep(0.7)
            if parent:
                return self.find_elements(by=by, value=value, parent=parent)
            if timeout > 0:
                self.wait(timeout).until(EC.presence_of_all_elements_located((by, value)))
            return self.find_elements(by=by, value=value)
        except:
            pass
        return []

    def get_element(self, by, value, timeout=6, equal=None, contains=None, parent=None):
        try:
            time.sleep(0.7)
            if timeout > 0:
                self.wait(timeout).until(EC.presence_of_element_located((by, value)))
            return self.find_element(by=by, value=value, equal=equal, contains=contains, parent=parent)
        except:
            pass
        return None

    def get_by_xpath(self, value, timeout=6, equal=None, contains=None, parent=None):
        return self.get_element(by=By.XPATH, value=value, contains=contains, timeout=timeout, equal=equal, parent=parent)

    def get_by_xpath_s(self, value, timeout=6, parent=None):
        return self.get_elements(by=By.XPATH, value=value, timeout=timeout, parent=parent)

    def get_by_id(self, value, timeout=6):
        return self.get_element(by=By.ID, value=value, timeout=timeout)

    def get_by_name(self, value, timeout=6):
        return self.get_element(by=By.NAME, value=value, timeout=timeout)

    def get_by_css(self, value, timeout=6):
        return self.get_element(by=By.CSS_SELECTOR, value=value, timeout=timeout)

    def get_by_class(self, value, timeout=6):
        return self.get_element(by=By.CLASS_NAME, value=value, timeout=timeout)

    def get_by_class_s(self, value, timeout=6):
        return self.get_elements(by=By.CLASS_NAME, value=value, timeout=timeout)

    def get_select(self, by, value, timeout=6, parent=None) -> None or Select:
        try:
            time.sleep(0.7)
            if timeout > 0:
                self.wait(timeout).until(EC.presence_of_element_located((by, value)))
            element = self.find_element(by=by, value=value, parent=parent)
            if element:
                return Select(element)
        except:
            pass
        return None

    def get_select_by_xpath(self, value, timeout=6, parent=None) -> None or Select:
        return self.get_select(by=By.XPATH, value=value, timeout=timeout, parent=parent)

    def get_select_by_id(self, value, timeout=6, parent=None) -> None or Select:
        return self.get_select(by=By.ID, value=value, timeout=timeout, parent=parent)

    def input_element(self, by, value, data, clear=False, timeout=6):
        element = self.get_element(by=by, value=value, timeout=timeout)
        if element:
            element.click()
            if clear:
                element.clear()
            element.send_keys(data)
            return element
        return False

    def input_by_xpath(self, value, data, clear=False, timeout=6):
        return self.input_element(by=By.XPATH, value=value, data=data, clear=clear, timeout=timeout)

    def input_by_id(self, value, data, clear=False, timeout=6):
        return self.input_element(by=By.ID, value=value, data=data, clear=clear, timeout=timeout)

    def input_by_name(self, value, data, clear=False, timeout=6):
        return self.input_element(by=By.NAME, value=value, data=data, clear=clear, timeout=timeout)

    def input_by_css(self, value, data, clear=False, timeout=6):
        return self.input_element(by=By.CSS_SELECTOR, value=value, data=data, clear=clear, timeout=timeout)

    def input_by_class(self, value, data, clear=False, timeout=6):
        return self.input_element(by=By.CLASS_NAME, value=value, data=data, clear=clear, timeout=timeout)

    def visibility_element(self, by, value, timeout=6):
        try:
            time.sleep(0.7)
            if timeout > 0:
                self.wait(timeout).until(EC.visibility_of_element_located((by, value)))
            return True
        except:
            pass
        return False

    def visibility_by_xpath(self, value, timeout=6):
        return self.visibility_element(by=By.XPATH, value=value, timeout=timeout)

    def visibility_by_id(self, value, timeout=6):
        return self.visibility_element(by=By.ID, value=value, timeout=timeout)

    def visibility_by_name(self, value, timeout=6):
        return self.visibility_element(by=By.NAME, value=value, timeout=timeout)

    def scroll_to(self, element):
        self.actions.move_to_element(element).perform()
    def hold_ctrl(self):
        """Hàm giữ phím Ctrl."""
        self.actions.key_down(Keys.CONTROL).perform()

    def release_ctrl(self):
        """Hàm nhả phím Ctrl."""
        self.actions.key_up(Keys.CONTROL).perform()
    #
    def select_all(self, element):
        self.exec_script("arguments[0].select();", element)

    def clear_content(self, element):
        self.exec_script("arguments[0].value = '';", element)
    def input_text(self, element, text):
        js_script = """
        arguments[0].value = '{}';
        arguments[0].dispatchEvent(new Event('input', {{ bubbles: true }}));
        arguments[0].dispatchEvent(new Event('change', {{ bubbles: true }}));
        """.format(text)
        self.exec_script(js_script, element)
    def tab_through(self):
        self.actions.key_down(Keys.TAB).perform()
    def drag_and_drop(self, element_from, element_to):
        action = self.actions.drag_and_drop(element_from, element_to)
        action.perform()

    def refresh(self):
        self.client.refresh()

    def destroy(self):
        self.client.close()
