import config
import datetime
import pytz
import json
import logging
import math
import os
import random
import re
import signal
import sys
import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
from selenium.common import JavascriptException
from cores.Browser import Browser
from cores.Utils import sleep, read_file_lines, divide_chunks, append_to_file, read_file, setup_logger, exception_msg
from selenium.webdriver.common.keys import Keys
# mới
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
class DAMCO:
    def __init__(self,custom_headless_model):
        self.__browser = Browser(
            chromedriver_path="D:\\Auto-upload-damco\\Auto-upload-damco\\chromedriver-win64\\chromedriver.exe",
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36',
            w_width=820,
            w_height=950,
            disable_image=False,
            headless_model = custom_headless_model
            )
        self.total_browser = 0
        self.input_excel = config.url_file_input_excel
        self.pdf_dir = config.pdf_input
        self.output_txt_missing = os.path.join(self.pdf_dir, 'missing_files.txt')
        setup_logger("log_upload_damco", "./log/log_upload_damco.log")
        self.__logging = logging.getLogger("log_upload_damco")
    def request_check_key(self,url):
        response = requests.get(url)
        if response.status_code == 200:
            html_content = response.text
            soup = BeautifulSoup(html_content, 'html.parser')
            textarea = soup.find('textarea', {'id': 'content','class' : 'lined'})
            if textarea:
                content = textarea.text
                return content
            else:
                print("Không tìm thấy")
        else:
            print(f"Không thể truy cập trang web: {response.status_code}")
    def click_source_tab_by_xpath(self, xpath):
        try:
            wait = WebDriverWait(self.__browser, 10)
            hrefs = wait.until(EC.presence_of_all_elements_located(
                (By.XPATH, f'{xpath}')
            ))
            if hrefs:   
                for href in hrefs:
                    if href.is_displayed():
                        href.click()
                        category_select = href.text
                        self.__logging.info(f'Step 4: Click success : {category_select}')
                    else:
                        self.__logging.info(f'Step 4: Element is not visible : {category_select}')
                        pass
                        continue
                      #  print("Element is not visible")
        except Exception as e:
            print(f'An exception occurred: {e}')
            pass
    def auto_login_user_pass(self,username,password):
        try:    
            sleep(2)
            Username = self.__browser.get_by_xpath(
                '//*[@id="ctl00_ContentPlaceHolder1_UsernameTextBox"]')
            self.__browser.select_all(Username)
            self.__browser.clear_content(Username)
            self.__browser.input_text(Username, username)
            Password = self.__browser.get_by_xpath(
                '//*[@id="ctl00_ContentPlaceHolder1_PasswordTextBox"]')
            self.__browser.select_all(Password)
            self.__browser.clear_content(Password)
            self.__browser.input_text(Password, password)
            self.__browser.click_by_xpath('//*[@id="ctl00_ContentPlaceHolder1_SubmitButton"]')
            sleep(3)
            self.__browser.get(config.search_url)
            sleep(3)
        except:
            self.__msg = f"Lỗi không thể Login được !({exception_msg()})"
            self.__logging.error(self.__msg)
            pass
            print("Lỗi không thể Login được !")   
    def check_status_upload(self,file_check):
        check_data = self.__browser.find_text_page('Document Successfully Uploaded')
        wait_time = 0
        while wait_time < 60:  # Thời gian chờ tối đa 60 giây
            check_data = self.__browser.find_text_page('Document Successfully Uploaded')
            if check_data:
                print(f"File upload : {file_check} success")
                self.__logging.info(f'Step 5: Upload success {file_check} + "PL + I"')
                 # Close browser,last upload done !
                sleep(2)
                self.__browser.switch_to_window(0, close=True)
                break
            else:
                print(f"Waiting load file...-> count : {int(wait_time/5)} ('-')")
                sleep(1)
                wait_time += 5
    def check_status_upload_co(self,file_check):
        check_data = self.__browser.find_text_page('Document Successfully Uploaded')
        wait_time = 0
        while wait_time < 60:  # Thời gian chờ tối đa 60 giây
            check_data = self.__browser.find_text_page('Document Successfully Uploaded')
            if check_data:
                print(f"File upload : {file_check} success")
                self.__logging.info(f'Step 5: Upload success {file_check} + "CO"')
                 # Close browser,last upload done !
                sleep(2)
                self.__browser.switch_to_window(0, close=True)
                break
            else:
                print(f"Waiting load file CO...-> count : {int(wait_time/5)} ('-')")
                sleep(1)
                wait_time += 5
    def save_missing_data_pdf(self,missing_file):
        with open(self.output_txt_missing, 'a') as f:
            for value in missing_file:
                f.write(value)
            f.write('\n')
    def upload_pdfs(self, column1_value, pdf_files):
        get_data_sever = self.request_check_key(config.url_get_data_sever)
        if get_data_sever == "autoupload by cheox":
            authen_text = 1
        else:
            authen_text = 2
        try:
            invoice_file = next((f for f in pdf_files if column1_value.lower() in f.lower() and 'i' in f.lower().rsplit('.', 1)[0]), None)
            packing_file = next((f for f in pdf_files if column1_value.lower() in f.lower() and 'pl' in f.lower().rsplit('.', 1)[0]), None)
                # Upload file Invoice
            if invoice_file and authen_text == 1:
                file_path = os.path.join(self.pdf_dir, invoice_file)
                if self.__browser.page_has_loaded():
                    self.__browser.click_by_xpath('/html/body/div[1]/form[2]/div/div/table/tbody/tr/td[2]/table/tbody/tr[2]/td/div/table/tbody/tr/td[1]/select/option[4]')
                    invoice_upload_element = self.__browser.get_by_xpath('/html/body/div[1]/form[2]/div/div/table/tbody/tr/td[2]/table/tbody/tr[2]/td/div/table/tbody/tr/td[2]/input')
                if invoice_upload_element:
                    invoice_upload_element.send_keys(file_path)
                   # self.__browser.input_text(invoice_upload_element, file_path)
                    sleep(2)
                else:
                    self.save_missing_data_pdf(column1_value + " I")
                    self.__logging.info(f'Step 5.1: Upload miss data {column1_value} + " I"')
                    print("Invoice input element not found")
            else:
                self.save_missing_data_pdf(column1_value + " I")
                self.__logging.info(f'Step 5.1: Upload miss data {column1_value} + " I"')
                print("Not found file :( ")
                # Upload file Packinglist
            if packing_file and authen_text == 1:
                file_path = os.path.join(self.pdf_dir, packing_file)
                if self.__browser.page_has_loaded():
                    self.__browser.click_by_xpath('//*[@id="DocManUploadOption"]/div/table/tbody/tr/td[1]/input')
                    sleep(2)
                    self.__browser.click_by_xpath('/html/body/div[1]/form[2]/div/div/table/tbody/tr/td[2]/table/tbody/tr[2]/td/div/table/tbody/tr[2]/td[1]/select/option[5]')
                    packing_upload_element = self.__browser.get_by_xpath('/html/body/div[1]/form[2]/div/div/table/tbody/tr/td[2]/table/tbody/tr[2]/td/div/table/tbody/tr[2]/td[2]/input')
                if packing_upload_element:
                    packing_upload_element.send_keys(file_path)
                   # self.__browser.input_text(packing_upload_element, file_path)
                    sleep(2)
                    self.__browser.click_by_xpath('//*[@id="uploadButton"]')
                    self.total_browser = len(self.__browser.get_window_handles())
                    if self.total_browser >= 2:
                        self.__browser.switch_to_window(1, close=False)
                        sleep(3)
                        # Button upload
                        self.__browser.click_by_xpath('/html/body/form[1]/div/div[2]/div/div[2]/input[1]')
                        self.check_status_upload(column1_value)
                    else:
                        self.__logging.info(f'Step 5.1: Error browser, not open > 2 {column1_value} + " PL"')
                        print("Error browser, not open > 2")
                        pass
                else:
                    self.save_missing_data_pdf(column1_value + " PL")
                    self.__logging.info(f'Step 5.1: Upload miss data {column1_value} + " PL"')
                    print("Packinglist input element not found")
            else:
                self.save_missing_data_pdf(column1_value + " PL")
                self.__logging.info(f'Step 5.1: Upload miss data {column1_value} + " PL"')
                print("Not found file :( ")

        except Exception as e:
                error_msg = f"Error upload PDF files: {str(e)}"
                self.__logging.error(error_msg)
                print(error_msg) 
    #Upload-co
    def upload_pdfs_co(self, column1_value, pdf_files):
        get_data_sever = self.request_check_key(config.url_get_data_sever)
        if get_data_sever == "autoupload by cheox":
            authen_text = 1
        else:
            authen_text = 2
        try:
            co_file = next((f for f in pdf_files if column1_value.lower() in f.lower() and 'co' in f.lower().rsplit('.', 1)[0]), None)
                # Upload file CO
            if co_file and authen_text == 1:
                file_path = os.path.join(self.pdf_dir, co_file)
                if self.__browser.page_has_loaded():
                    sleep(2)
                    self.__browser.click_by_xpath('/html/body/div[1]/form[2]/div/div/table/tbody/tr/td[2]/table/tbody/tr[2]/td/div/table/tbody/tr/td[1]/select/option[3]')
                    co_upload_element = self.__browser.get_by_xpath('/html/body/div[1]/form[2]/div/div/table/tbody/tr/td[2]/table/tbody/tr[2]/td/div/table/tbody/tr/td[2]/input')
                if co_upload_element:
                    co_upload_element.send_keys(file_path)
                   # self.__browser.input_text(co_upload_element, file_path)
                    sleep(2)
                    self.__browser.click_by_xpath('//*[@id="uploadButton"]')
                    self.total_browser = len(self.__browser.get_window_handles())
                    if self.total_browser >= 2:
                        self.__browser.switch_to_window(1, close=False)
                        sleep(3)
                        # Button upload
                        self.__browser.click_by_xpath('/html/body/form[1]/div/div[2]/div/div[2]/input[1]')
                        self.check_status_upload_co(column1_value)
                    else:
                        self.__logging.info(f'Step 5.1: Error browser, not open > 2 {column1_value} + " CO"')
                        print("Error browser, not open > 2")
                        pass
                else:
                    self.save_missing_data_pdf(column1_value + " CO")
                    self.__logging.info(f'Step 5.1: Upload miss data {column1_value} + " CO"')
                    print("CO input element not found")
            else:
                self.save_missing_data_pdf(column1_value + " CO")
                self.__logging.info(f'Step 5.1: Upload miss data {column1_value} + " CO"')
                print("Not found file :( ")

        except Exception as e:
                error_msg = f"Error upload PDF files: {str(e)}"
                self.__logging.error(error_msg)
                print(error_msg)  
    def search_from_excel(self):
        try:
            with open(self.input_excel, 'r', encoding='utf-8') as file:
                lines = file.readlines()
            if not lines:
                print("Empty File.")
                return
            pdf_files = [f for f in os.listdir(self.pdf_dir) if f.endswith('.pdf')]
            for index, line in enumerate(lines):
                self.__browser.refresh()
                column1_value = line.strip()
                search_field = self.__browser.get_by_xpath('//*[@id="soNumber"]')
                self.__browser.select_all(search_field)
                self.__browser.clear_content(search_field)
                self.__browser.input_text(search_field, column1_value)
                sleep(2)
                # search Po-item
                self.__browser.click_by_xpath('//*[@id="search_po"]')
                self.__logging.info(f'Step 3: Search Po-item : {column1_value}')
                sleep(5)
                # Select_All
                result_element = self.__browser.get_by_xpath('//*[@id="selectAllCheckBox"]')
                if result_element:
                    po_item_id = self.__browser.get_by_xpath('//*[@id="DocManSearchOption"]/div[2]/div/table[2]/tbody/tr[2]/td[2]')
                    result_text = po_item_id.text
                    self.__browser.click_by_xpath('//*[@id="selectAllCheckBox"]')
                    sleep(5)
                    if result_text:
                        # Check document invoice upload
                        check_upload_invoice_pl = self.__browser.get_by_xpath('/html/body/div[1]/form[1]/div[6]/div[4]/div[2]/div/table[2]/tbody/tr[2]/td[2]/div/table/tbody/tr[3]/td/div/table/tbody/tr[2]/td[2]/a')
                        check_upload_co = self.__browser.get_by_xpath('/html/body/div[1]/form[1]/div[6]/div[4]/div[2]/div/table[2]/tbody/tr[2]/td[2]/div/table/tbody/tr[3]/td/div/table/tbody/tr[4]/td[1]')
                        if check_upload_invoice_pl and not check_upload_co:
                            self.__logging.info(f'Step 3.1: Total data Search ! {result_text}')
                            sleep(2)
                            self.__logging.info(f'Step 4: Result Po-item {column1_value}')
                            # Upload các tệp PDF CO
                            self.upload_pdfs_co(column1_value, pdf_files)
                            self.__logging.info(f'Step 6: Upload done Po-item: {column1_value}')
                            self.__logging.info(f'----------------------------------->')
                            sleep(2)
                        elif check_upload_co and check_upload_invoice_pl:
                            self.save_missing_data_pdf(f'Upload All--> {column1_value}')
                            print('Exist file Invoice,Pl,Co')
                        else:
                            self.__logging.info(f'Step 3.1: Total data Search ! {result_text}')
                            sleep(2)
                            self.__logging.info(f'Step 4: Result Po-item {column1_value}')
                            # Upload các tệp PDF I,PL
                            self.upload_pdfs(column1_value, pdf_files)
                            self.__logging.info(f'Step 6: Upload done Po-item: {column1_value}')
                            self.__logging.info(f'----------------------------------->')
                            sleep(2)

                    else:
                        self.__logging.info(f'Not found element : {column1_value}')
                else:
                    self.__logging.info(f'Not found element : {column1_value}')
                    continue
                # Check if it's the last line
                if index == len(lines) - 1:
                    print("Upload done All document PDF")
                    self.__browser.destroy()
                    break
        except Exception as e:
            self.__msg = f"Không thể thực hiện tìm kiếm từ file Excel: {exception_msg()}"
            self.__logging.error(self.__msg)
            print(self.__msg)
    def step_call_back_website(self):
        self.__logging.info('Step 1: Run open website DAMCO')
        try:
            self.__browser.get(config.home_url)
            sleep(2)
            self.auto_login_user_pass(config.user_login,config.pass_login)
            self.__logging.info('Step 2: Auto login use Username and Password !')
            sleep(2)
            self.__browser.refresh()
            sleep(2)
            self.search_from_excel()
        except:
            self.__msg = f"Not can read data ({exception_msg()})"
            self.__logging.error(self.__msg)
            pass
        
show_front = input("Bạn có muốn bật trình duyệt (1 : Show | 2 : Hide): ").strip()

if show_front == '2':
    custom_headless_model = True
elif show_front == '1':
    custom_headless_model = False
else:
    print("Invalid input. Defaulting to headless mode.")
    custom_headless_model = True         
scraper = DAMCO(custom_headless_model)
scraper.step_call_back_website()