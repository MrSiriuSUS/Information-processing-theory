from collections import Counter
from heapq import heappush, heappop
import tkinter as tk
from tkinter import ttk, messagebox
import math
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np



def vernam_cipher(s, key):
    if len(key) < len(s):
        raise ValueError("Ключ должен быть не короче сообщения.")
    result = ''
    for i in range(len(s)):
        n = ord(s[i]) ^ ord(key[i])
        st = ""
        for i in range(8):
            st += str(n % 2)
            n = n // 2
        else:
            result += ''.join(reversed(st))
            result += " "
    return result

def execute_task():
    selected_task = task_var.get()
    if selected_task == "Рассчитать энтропию и избыточность":
        try:
            message = entry1.get().strip()
            if not message:
                raise ValueError("Сообщение пустое.")
            entropy1(message)
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
    elif selected_task == "Рассчитать энтропию объединения двух ансамблей":
        entropy2()
    elif selected_task == "Зашифровать сообщение шифром Вернама":
        cipher()
    elif selected_task == "Представить сообщение в бинарном коде":
        binary(entry1.get())
    elif selected_task == "Построить оптимальный код для сообщения":
        optimal_huffman()
    elif selected_task == "Физическое кодирование":
        manchester(get_encoded_message(entry1.get(), entry2.get()).replace(" ", ""))
    elif selected_task == "Определить минимальный уровень сигнала":
        signal_level()
    elif selected_task == "Пропускная способность и скорость передачи":
        bandwidth()
    else:
        messagebox.showinfo("Информация", "Задание не выбрано")

def entropy1(message):
    try:
        
        char_counts = Counter(message)
        total_chars = len(message)
        probabilities = {char: count / total_chars for char, count in char_counts.items()}
        entropy = -sum(p * math.log2(p) for p in probabilities.values())
        n = len(probabilities)
        max_entropy = math.log2(n) if n > 1 else 0
        redundancy = (max_entropy - entropy) / max_entropy if max_entropy > 0 else 0
        result = f"H(X) = {entropy:.6f}\nH max = {max_entropy:.6f}\nR = {redundancy:.6f}\n\nВероятности символов:\n"
        
        for char, prob in probabilities.items():
            result += "p("f"'{char}') = {prob:.4f}\n"
        result_label.config(text=result)
        
        return result
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось выполнить расчёт: {e}")

def entropy2():
    # Совместное распределение вероятностей
    joint_probabilities = [
        [0.094, 0.03, 0.028, 0.07, 0.01, 0.016, 0.023, 0.04],  # y1
        [0.08, 0.025, 0.032, 0.04, 0.04, 0.027, 0.065, 0.03],  # y2
        [0.026, 0.045, 0.04, 0.09, 0.05, 0.057, 0.012, 0.03]   # y3
    ]

    def calculate_joint_entropy(joint_prob):
        entropy = 0
        for row in joint_prob:
            for p in row:
                if p > 0:
                    entropy -= p * math.log2(p)
        return entropy

    def calculate_conditional_entropy(joint_prob):
        conditional_entropy = 0
        row_sums = [sum(row) for row in joint_prob]  # p(y)
        for y_idx, row in enumerate(joint_prob):
            for p in row:
                if p > 0:
                    p_y = row_sums[y_idx]
                    p_x_given_y = p / p_y
                    conditional_entropy -= p * math.log2(p_x_given_y)
        return conditional_entropy

    def calculate_conditional_entropy_y_given_x(joint_prob):
        conditional_entropy = 0
        col_sums = [sum(row[i] for row in joint_prob) for i in range(len(joint_prob[0]))]  # p(x)
        for x_idx in range(len(joint_prob[0])):  # Проходим по столбцам
            for y_idx in range(len(joint_prob)):  # Проходим по строкам
                p_xy = joint_prob[y_idx][x_idx]
                if p_xy > 0:
                    p_x = col_sums[x_idx]
                    p_y_given_x = p_xy / p_x
                    conditional_entropy -= p_xy * math.log2(p_y_given_x)
        return conditional_entropy

    def calculate_marginal_entropies(joint_prob):
        col_sums = [sum(row[i] for row in joint_prob) for i in range(len(joint_prob[0]))]  # p(x)
        row_sums = [sum(row) for row in joint_prob]  # p(y)
        
        entropy_x = -sum(p * math.log2(p) for p in col_sums if p > 0)
        entropy_y = -sum(p * math.log2(p) for p in row_sums if p > 0)
        
        return entropy_x, entropy_y

    try:
        joint_entropy = calculate_joint_entropy(joint_probabilities)
        conditional_entropy_x_given_y = calculate_conditional_entropy(joint_probabilities)
        conditional_entropy_y_given_x = calculate_conditional_entropy_y_given_x(joint_probabilities)
        marginal_entropy_x, marginal_entropy_y = calculate_marginal_entropies(joint_probabilities)
        independent_joint_entropy = marginal_entropy_x + marginal_entropy_y

        # Создаём новое окно
        entrop_window = tk.Toplevel()
        entrop_window.title("Рассчёт энтропии объединения двух ансамблей")
        entrop_window.geometry("800x500")

        # Создаём таблицу для совместных вероятностей
        joint_prob_tree = ttk.Treeview(entrop_window, columns=("x1", "x2", "x3", "x4", "x5", "x6", "x7", "x8"), show="headings", height=6)
        for i in range(1, 9):
            joint_prob_tree.heading(f"x{i}", text=f"x{i}")
            joint_prob_tree.column(f"x{i}", width=80, anchor=tk.CENTER)

        # Добавляем строки (y1, y2, y3)
        for idx, row in enumerate(joint_probabilities, start=1):
            joint_prob_tree.insert("", tk.END, values=row)

        joint_prob_tree.pack(fill=tk.BOTH, expand=True, pady=10)

        # Формируем текст результата расчётов
        result = (
            f"Результаты расчётов:\n"
            f"H(X, Y) (общая энтропия) = {joint_entropy:.6f}\n"
            f"H(X) (энтропия источника X) = {marginal_entropy_x:.6f}\n"
            f"H(Y) (энтропия источника Y) = {marginal_entropy_y:.6f}\n"
            f"H*(X, Y) (для независимых источников) = {independent_joint_entropy:.6f}\n"
            f"H(X|Y) (условная энтропия X при Y) = {conditional_entropy_x_given_y:.6f}\n"
            f"H(Y|X) (условная энтропия Y при X) = {conditional_entropy_y_given_x:.6f}\n"
            
        )

        # Метка для результата
        result_label_entropy = tk.Label(entrop_window, text = result, justify = tk.LEFT, font = ("Times New Roman", 14), anchor = "w")
        result_label_entropy.pack(fill = tk.BOTH, expand = True, pady = 10)

    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось выполнить расчёт: {e}")

def cipher():
    try:
        result_label.config(text="Шифротекст: " + str(vernam_cipher(entry1.get(), entry2.get())))
    except ValueError as e:
        messagebox.showerror("Ошибка", str(e))

def binary(message):
    try:
        result = ""
        s = ""
        for char in message:
            n = ord(char)
            st = ""
            for i in range(8):
                st += str(n % 2)
                n = n // 2
            else:
                s += ''.join(reversed(st))
                s += " "
        result += s + "\n\n"
        result += entropy1(s.replace(" ", ""))
        result_label.config(text = result)
    except ValueError as e:
        messagebox.showerror("Ошибка", str(e))
        
        
class HuffmanNode:
    def __init__(self, char=None, left=None, right=None):
        self.char = char
        self.left = left
        self.right = right

def generate_codes(node, prefix="", code_map=None):
    if code_map is None:
        code_map = {}

    if node:
        if node.char is not None:  # Листовой узел
            code_map[node.char] = prefix
        else:
            generate_codes(node.left, prefix + "0", code_map)
            generate_codes(node.right, prefix + "1", code_map)

    return code_map

# Построение фиксированного дерева Хаффмана для заданных кодировок
def fixed_huffman_tree():
    return HuffmanNode(
        left=HuffmanNode(
            left=HuffmanNode(
                left=HuffmanNode(char='19'),  # 000
                right=HuffmanNode(char='15')  # 001
            ),
            right=HuffmanNode(
                left=HuffmanNode(char='18'),  # 010
                right=HuffmanNode(char='8')  # 011
            )
        ),
        right=HuffmanNode(
            left=HuffmanNode(char='20'),  # 10
            right=HuffmanNode(
                left=HuffmanNode(
                    left=HuffmanNode(char='22'),  # 1100
                    right=HuffmanNode(char='31')  # 1101
                ),
                right=HuffmanNode(
                    left=HuffmanNode(char='11'),  # 1110
                    right=HuffmanNode(char='0')  # 1111
                )
            )
        )
    )

def get_encoded_message(message, key):
    # Применяем шифр Вернама к сообщению
    encrypted_binary = vernam_cipher(message, key).split()
    encrypted_message = []

    # Преобразуем из бинарного представления в числа
    for binary_str in encrypted_binary:
        num = int(binary_str, 2)
        encrypted_message.append(str(num))
    
    # Создаём фиксированное дерево Хаффмана
    huffman_tree = fixed_huffman_tree()
    
    # Генерируем таблицу кодов
    huffman_codes = generate_codes(huffman_tree)
    
    # Кодируем сообщение с помощью таблицы Хаффмана
    try:
        encoded_message = ''.join(huffman_codes[char] + " " for char in encrypted_message)
    except KeyError as e:
        raise ValueError(f"Символ '{e.args[0]}' отсутствует в таблице Хаффмана.")
    
    return encoded_message.strip()

def optimal_huffman():
    try:
        message = entry1.get().strip()
        if not message:
            raise ValueError("Сообщение пустое.")
        
        key = entry2.get()
        if not key:
            raise ValueError("Ключ шифрования отсутствует.")
        
        # Получаем закодированное сообщение через отдельную функцию
        encoded_message = get_encoded_message(message, key)
        
        result = "Фиксированный код Хаффмана:\n"
        
        # Создаём фиксированное дерево Хаффмана
        huffman_tree = fixed_huffman_tree()
        
        # Генерируем таблицу кодов
        huffman_codes = generate_codes(huffman_tree)
        
        for char, code in huffman_codes.items():
            result += f"'{char}': {code}\n"
        result += f"\nЗакодированное сообщение:\n{encoded_message}"
        result += "\n\n" + entropy1(encoded_message.replace(" ", ""))

        result_label.config(text=result)
    except ValueError as e:
        messagebox.showerror("Ошибка", str(e))

        
def manchester(binary_sequence, symbol_duration=0.5e-3, samples_per_symbol=100):
    # Параметры для построения
    t = np.arange(0, len(binary_sequence) * 2 * symbol_duration, symbol_duration / samples_per_symbol)

    # Инициализация сигналов
    manchester_signal = np.zeros(len(t))
    clock_signal = np.zeros(len(t))
    bit_signal = np.zeros(len(t))

    # Новые амплитуды
    bit_level = 1
    clock_level = 1
    manchester_high = 1
    manchester_low = 0

    # Генерация манчестерского I, тактового и битового сигналов
    for i, bit in enumerate(binary_sequence):
        start = i * 2 * samples_per_symbol  # Каждый бит в Manchester-1 кодируется двумя символами
        mid = start + samples_per_symbol
        end = (i + 1) * 2 * samples_per_symbol

        # Тактовый сигнал
        clock_signal[start:mid] = clock_level
        clock_signal[mid:end] = 0

        # Битовый сигнал
        bit_signal[start:end] = bit_level if bit == '1' else 0

        # Манчестерский код
        if bit == '1':
            manchester_signal[start:mid] = manchester_low
            manchester_signal[mid:end] = manchester_high
        else:
            manchester_signal[start:mid] = manchester_high
            manchester_signal[mid:end] = manchester_low

    # Построение графиков
    plt.figure(figsize=(16, 8))

    # График битового сигнала
    plt.subplot(3, 1, 1)
    plt.plot(t, bit_signal, color='g', linewidth=2, drawstyle='steps-post')
    plt.title("Битовый сигнал")
    plt.xlabel("Время [с]")
    plt.ylabel("Значение бита")
    plt.ylim(-0.02, bit_level + 0.5)
    plt.yticks(np.arange(0, bit_level + 0.5, 1))  # Изменяем цену деления по оси Y
    plt.grid(True)

    # Добавление меток битов над переходами
    for i, bit in enumerate(binary_sequence):
        plt.text(i * 2 * symbol_duration + symbol_duration, bit_level + 0.2, bit, ha='center', va='bottom', fontsize=10, color='g')

    # Вертикальные линии для синхронизации
    for i in range(len(binary_sequence)):
        plt.axvline(i * 2 * symbol_duration, color='gray', linestyle='--', linewidth=0.5)

    # График тактового сигнала
    plt.subplot(3, 1, 2)
    plt.plot(t, clock_signal, color='r', linewidth=2)
    plt.title("Тактовый сигнал")
    plt.ylabel("Уровень тактового сигнала (В)")
    plt.ylim(-0.05, clock_level + 1)
    plt.yticks(np.arange(0, clock_level + 0.5, 0.5))  # Цена деления по оси Y для тактового сигнала
    plt.grid(True)

    # Вертикальные линии для синхронизации
    for i in range(len(binary_sequence)):
        plt.axvline(i * 2 * symbol_duration, color='gray', linestyle='--', linewidth=0.5)

    # График манчестерского кода
    plt.subplot(3, 1, 3)
    plt.plot(t, manchester_signal, color='b', linewidth=2)
    plt.title("Манчестерское кодирование")
    plt.ylabel("Уровень сигнала (В)")
    plt.ylim(manchester_low - 1, manchester_high + 1)
    plt.yticks(np.arange(manchester_low, manchester_high + 0.5, 1))  # Цена деления для оси Y манчестерского кода
    plt.grid(True)

    # Добавление меток битов над переходами
    for i, bit in enumerate(binary_sequence):
        plt.text(i * 2 * symbol_duration + symbol_duration, manchester_high + 0.2, bit, ha='center', va='bottom', fontsize=10, color='b')

    # Вертикальные линии для синхронизации
    for i in range(len(binary_sequence)):
        plt.axvline(i * 2 * symbol_duration, color='gray', linestyle='--', linewidth=0.5)

    # Добавление информации о ширине полосы частот
    F_bandwidth = 2 / symbol_duration
    plt.figtext(0.5, 0.01, f"Ширина полосы частот F = 2 / T символа = {F_bandwidth:.2f} Гц", ha="center", fontsize=12, color="black")

    # Показ графиков
    plt.tight_layout()
    plt.show()
        
def signal_level():
    try:
        message = get_encoded_message(entry1.get(), entry2.get()).replace(" ", "")
        frequency = 2 / 0.5e-3
        nois = frequency * pow(10, -5)
        char_counts = Counter(message)
        total_chars = len(message)
        probabilities = {char: count / total_chars for char, count in char_counts.items()}
        entropy = -sum(p * math.log2(p) for p in probabilities.values())
        n = len(probabilities)
        max_entropy = math.log2(n) if n > 1 else 0
        signal = nois * (pow(2, (max_entropy - entropy) / (0.5 * pow(10, -3) * frequency)) - 1)
        result = f"Уровень шума = {nois:.2f}\nУровень сигнала = {signal:.9f}"
        result_label.config(text = result)
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось выполнить расчёт: {e}")

def bandwidth():
    try:
        message = get_encoded_message(entry1.get(), entry2.get()).replace(" ", "")
        char_counts = Counter(message)
        total_chars = len(message)
        probabilities = {char: count / total_chars for char, count in char_counts.items()}
        entropy = -sum(p * math.log2(p) for p in probabilities.values())
        n = len(probabilities)
        max_entropy = math.log2(n) if n > 1 else 0
        bandwidth = (max_entropy + 0.1 * math.log2(0.1) + 0.9 * math.log2(0.9)) / (0.5 * pow(10, -3))
        transfer_rate = (entropy + 0.1 * math.log2(0.1) + 0.9 * math.log2(0.9)) / (0.5 * pow(10, -3))
        result = f"Пропускная способность = {bandwidth:.3f}\nСкорость передачи = {transfer_rate:.3f}"
        result_label.config(text = result)
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось выполнить расчёт: {e}")
        
# Создаем главное окно
root = tk.Tk()
root.title("Теория обработки информации")

# Поля ввода с начальными значениями
entry1_var = tk.StringVar(value="cavesofice")
entry1 = tk.Entry(root, textvariable=entry1_var, width=90, font=("Times New Roman", 16))
entry1.grid(row=0, column=1, padx=5, pady=5)
entry1_label = tk.Label(root, text="Сообщение:")
entry1_label.grid(row=0, column=0, padx=5, pady=5)

entry2_var = tk.StringVar(value='luemappihq')
entry2 = tk.Entry(root, textvariable=entry2_var, width=90, font=("Times New Roman", 16))
entry2.grid(row=1, column=1, padx=5, pady=5)
entry2_label = tk.Label(root, text="Ключ шифрования:")
entry2_label.grid(row=1, column=0, padx=5, pady=5)

# Выпадающий список для выбора задания
task_var = tk.StringVar(value="Выберите задание")
task_menu = tk.OptionMenu(
    root, task_var, "Рассчитать энтропию и избыточность",
    "Рассчитать энтропию объединения двух ансамблей", 
    "Зашифровать сообщение шифром Вернама", 
    "Представить сообщение в бинарном коде", 
    "Построить оптимальный код для сообщения",
    "Физическое кодирование",
    "Определить минимальный уровень сигнала",
    "Пропускная способность и скорость передачи"
)
task_menu.grid(row=2, column=0, columnspan=2, pady=10)

# Кнопка выполнения задания
execute_button = tk.Button(root, text="Выполнить", command=execute_task)
execute_button.grid(row=3, column=0, columnspan=2, pady=10)

# Метка для результата
result_label = tk.Label(root, text="", justify=tk.LEFT, wraplength=800, anchor="w")
result_label.grid(row=4, column=0, columnspan=2, pady=10)

# Запуск приложения
root.mainloop()
