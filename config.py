import os
import glob
current_directory = os.getcwd()
url_file_input_excel = f"{current_directory}\\input-txt"
excel_path = glob.glob(os.path.join(url_file_input_excel, '*.txt'))
if excel_path:
    url_file_input_excel = excel_path[0]
home_url = 'https://portal.damco.com/Applications/shipper/'
search_url = 'https://booking.damco.com/ShipperPortalWeb/search_PO_SO?selectedShipperId=700074&selectedConsigneeId=541851'
pdf_input = f"{current_directory}\\input-pdf"
user_login = 'cleann'
pass_login = 'TlLTT2610'
url_get_data_sever = "https://inote.net/cheox1"