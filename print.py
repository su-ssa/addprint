import subprocess  # Модуль для запуска внешних процессов (здесь — PowerShell)
import tkinter as tk  # Основной модуль для создания GUI на Python
from tkinter import ttk, messagebox  # ttk — улучшенные виджеты, messagebox — окна сообщений


# Проверка корректности IP-адреса
def is_valid_ip(ip):
    parts = ip.split(".")  # Разбиваем IP по точкам
    if len(parts) != 4:  # Должно быть 4 части
        return False
    for part in parts:  # Проверяем каждую часть
        if not part.isdigit():  # Часть должна состоять из цифр
            return False
        num = int(part)  # Конвертируем в число
        if num < 0 or num > 255:  # Проверяем диапазон 0-255
            return False
    return True  # Если все проверки пройдены — возвращаем True


# Получение списка установленных драйверов принтеров Windows через PowerShell
def get_installed_printer_drivers():
    # PowerShell команда для получения имён драйверов принтеров
    ps_command = "Get-PrinterDriver | Select-Object -ExpandProperty Name"
    try:
        # Запуск PowerShell с получением результата в текстовом формате
        result = subprocess.run(
            ["powershell", "-Command", ps_command],
            capture_output=True,
            text=True,
            check=True,  # Выбрасывает исключение при ошибке
        )
        # Разбиваем вывод по строкам, убираем пустые
        drivers = [line.strip() for line in result.stdout.splitlines() if line.strip()]
        return drivers  # Возвращаем список драйверов
    except subprocess.CalledProcessError:  # Если команда не удалась
        return []  # Возвращаем пустой список


# Добавление сетевого принтера в систему через PowerShell
def add_network_printer(ip_address, printer_name, driver_name):
    # Скрипт PowerShell для создания порта и добавления принтера
    ps_command = f"""
    $portName = "IP_{ip_address}"  # Имя порта по IP
    if (-not (Get-PrinterPort -Name $portName -ErrorAction SilentlyContinue)) {{
        Add-PrinterPort -Name $portName -PrinterHostAddress "{ip_address}"  # Добавляем порт, если нет
    }}
    if (-not (Get-Printer -Name "{printer_name}" -ErrorAction SilentlyContinue)) {{
        Add-Printer -Name "{printer_name}" -DriverName "{driver_name}" -PortName $portName  # Добавляем принтер
    }}
    """
    try:
        # Запускаем PowerShell команду
        subprocess.run(["powershell", "-Command", ps_command], check=True)
        # Если всё удачно — показываем окно успеха
        messagebox.showinfo("Успех", f"Принтер '{printer_name}' успешно добавлен!")
    except subprocess.CalledProcessError as e:
        # Если ошибка — выводим сообщение об ошибке
        messagebox.showerror("Ошибка", f"Не удалось добавить принтер:\n{e}")


# Обработчик нажатия кнопки "Добавить принтер"
def on_add_printer():
    ip = ip_var.get().strip()  # Получаем IP из поля ввода
    name = name_entry.get().strip()  # Получаем имя принтера
    driver = driver_combo.get().strip()  # Получаем выбранный драйвер

    # Проверяем, что все поля заполнены
    if not ip or not name or not driver:
        messagebox.showwarning(
            "Внимание", "Пожалуйста, заполните IP, имя принтера и выберите драйвер."
        )
        return

    # Проверяем корректность IP
    if not is_valid_ip(ip):
        messagebox.showwarning(
            "Внимание",
            "Введите корректный IP адрес в формате X.X.X.X, где X от 0 до 255.",
        )
        return

    # Если валидация пройдена — вызываем функцию добавления принтера
    add_network_printer(ip, name, driver)


# Функция динамической валидации IP при вводе (вызывается при изменении в поле)
def ip_validation(*args):
    ip = ip_var.get()  # Получаем текущее значение IP
    if ip == "" or is_valid_ip(ip):  # Если пусто или валидный IP
        ip_warning_label.config(text="")  # Убираем предупреждение
        add_button.state(["!disabled"])  # Разрешаем кнопку
    else:
        ip_warning_label.config(text="Некорректный IP адрес")  # Показываем предупреждение
        add_button.state(["disabled"])  # Отключаем кнопку


# Создание главного окна
root = tk.Tk()
root.title("Добавление сетевого принтера")  # Заголовок окна
root.geometry("300x430")  # Размер окна
root.configure(bg="#f4f6f8")  # Цвет фона


# Настройка шрифтов и цветов
font_heading = ("Segoe UI", 16, "bold")  # Шрифт заголовка
font_label = ("Segoe UI", 11)  # Шрифт для ярлыков
font_entry = ("Segoe UI", 12)  # Шрифт для полей ввода
color_bg = "#f4f6f8"  # Фон
color_fg = "#2e2e2e"  # Цвет текста
color_entry_bg = "#ffffff"  # Цвет поля ввода
color_entry_border = "#dae1e7"  # Цвет рамки поля ввода
color_button_bg = "#0078d7"  # Цвет кнопки
color_button_hover = "#005a9e"  # Цвет кнопки при наведении
color_button_fg = "#ffffff"  # Цвет текста на кнопке
color_warning = "#c53929"  # Цвет предупреждения (красный)

# Заголовок формы
heading_label = tk.Label(
    root, text="Добавить сетевой принтер", font=font_heading, bg=color_bg, fg=color_fg
)
heading_label.pack(pady=(25, 20))  # Отступ сверху и снизу

# Надпись для поля IP адреса
tk.Label(
    root, text="IP адрес принтера:", font=font_label, bg=color_bg, fg=color_fg
).pack(anchor="w", padx=40)  # Выравнивание слева и отступ слева

# Переменная для поля IP адреса с привязкой к функции валидации
ip_var = tk.StringVar()
ip_var.trace_add("write", ip_validation)

# Поле ввода IP адреса с оформлением
ip_entry = tk.Entry(
    root,
    textvariable=ip_var,
    font=font_entry,
    bg=color_entry_bg,
    fg=color_fg,
    relief="flat",
    highlightthickness=1,
    highlightbackground=color_entry_border,
    highlightcolor=color_button_bg,
    insertbackground=color_fg,
)
ip_entry.pack(padx=40, pady=(5, 1), fill="x")  # Отступы и растягивание по ширине

# Метка для предупреждения по IP
ip_warning_label = tk.Label(
    root, text="", font=("Segoe UI", 9), fg=color_warning, bg=color_bg
)
ip_warning_label.pack(anchor="w", padx=40, pady=(0, 10))  # Отступы

# Надпись для поля имени принтера
tk.Label(root, text="Имя принтера:", font=font_label, bg=color_bg, fg=color_fg).pack(
    anchor="w", padx=40
)

# Поле ввода имени принтера
name_entry = tk.Entry(
    root,
    font=font_entry,
    bg=color_entry_bg,
    fg=color_fg,
    relief="flat",
    highlightthickness=1,
    highlightbackground=color_entry_border,
    highlightcolor=color_button_bg,
    insertbackground=color_fg,
)
name_entry.pack(padx=40, pady=(5, 20), fill="x")

# Надпись для выбора драйвера принтера
tk.Label(
    root, text="Выберите драйвер принтера:", font=font_label, bg=color_bg, fg=color_fg
).pack(anchor="w", padx=40)

# Комбобокс для выбора драйвера, наполняется списком драйверов из системы
driver_list = get_installed_printer_drivers()
driver_combo = ttk.Combobox(root, values=driver_list, font=font_entry, state="readonly")
driver_combo.pack(padx=40, pady=(5, 30), fill="x")

# Настройка стиля для кнопки
style = ttk.Style()
style.theme_use("default")
style.configure(
    "TButton",
    background=color_button_bg,
    foreground=color_button_fg,
    font=font_label,
    padding=10,
)
style.map(
    "TButton",
    background=[("active", color_button_hover)],
    foreground=[("active", color_button_fg)],
)

# Кнопка добавления принтера
add_button = ttk.Button(root, text="Добавить принтер", command=on_add_printer)
add_button.pack(pady=(0, 30), ipadx=15)

# Запуск главного цикла обработки событий
root.mainloop()
