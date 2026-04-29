import re
from flask import Flask, render_template, request, make_response, redirect, url_for

app = Flask(__name__)
app.secret_key = '123456789'  

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html', title='Главная')

@app.route('/request-info', methods=['GET', 'POST'])
def request_info():
    """Страница с отображением данных запроса"""
    
    form_submitted = False
    form_data = None
    
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
        form_submitted = True
        form_data = {
            'username': request.form.get('username', ''),
            'password': request.form.get('password', '')
        }
    
    response = make_response(render_template(
        'request_info.html',
        title='Данные запроса',
        form_submitted=form_submitted,
        form_data=form_data
    ))
    
    import random
    import time
    
    response.set_cookie('timestamp', str(int(time.time())), max_age=60*60*24)
    
    response.set_cookie('session_id', f'sess_{random.randint(1000, 9999)}', max_age=60*60*24)
    
    user_agent = request.headers.get('User-Agent', 'unknown')
    browser_type = 'Chrome' if 'Chrome' in user_agent else 'Firefox' if 'Firefox' in user_agent else 'Other'
    response.set_cookie('browser', browser_type, max_age=60*60*24)
    
    return response

def validate_phone(phone):
    """
    Проверяет номер телефона и возвращает (ошибка, очищенный_номер)
    """
    if not phone:
        return "Введите номер телефона", None
    
    allowed_chars = set('0123456789 ()-.+')
    phone_chars = set(phone)
    
    if not phone_chars.issubset(allowed_chars):
        return "Недопустимый ввод. В номере телефона встречаются недопустимые символы.", None
    
    digits = re.sub(r'\D', '', phone)
    digit_count = len(digits)
    
    if digit_count == 11:
        if digits[0] not in ['7', '8']:
            return "Недопустимый ввод. Неверное количество цифр.", None
    elif digit_count == 10:
        pass
    else:
        return "Недопустимый ввод. Неверное количество цифр.", None
    
    return None, digits

def format_phone(digits):
    """
    Форматирует номер в формат 8-***-***-**-**
    """
    if len(digits) == 11:
        if digits[0] in ['7', '8']:
            formatted = f"8-{digits[1:4]}-{digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
        else:
            formatted = f"{digits[0]}-{digits[1:4]}-{digits[4:7]}-{digits[7:9]}-{digits[9:11]}"
    else: 
        formatted = f"8-{digits[0:3]}-{digits[3:6]}-{digits[6:8]}-{digits[8:10]}"
    
    return formatted

@app.route('/phone-form', methods=['GET', 'POST'])
def phone_form():
    """Страница с формой проверки телефона"""
    error = None
    formatted_phone = None
    phone_value = ''
    
    if request.method == 'POST':
        phone_value = request.form.get('phone', '').strip()
        
        error, digits = validate_phone(phone_value)
        
        if not error and digits:
            formatted_phone = format_phone(digits)
    
    return render_template(
        'phone_form.html',
        title='Проверка телефона',
        error=error,
        formatted_phone=formatted_phone,
        phone_value=phone_value
    )

if __name__ == '__main__':
    app.run(debug=True)