from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws.append(['external_id', 'user_id', 'email', 'subject', 'message'])
ws.append(['ext_001', '123', 'test1@example.com', 'Привет', 'Текст письма 1'])
ws.append(['ext_002', '456', 'test2@example.com', 'Новости', 'Текст письма 2'])
ws.append(['ext_003', '789', 'invalid-email', 'Важно', 'Неправильный email'])
wb.save('test.xlsx')
print('Файл test.xlsx создан')