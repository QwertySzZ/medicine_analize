# main.py

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from PIL import Image, ImageTk
from diseases import DISEASES_TRANSLATED, get_disease_name
from translations import translate, validate_gender
from tests import compute_selected_metrics
from data import TESTS_MAP, CALCULATORS
import uuid

class PatientApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Patient Data Entry")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        self.patients = []
        self.lang = tk.StringVar(value="en")
        self.test_entries = []
        self.metric_vars = {}
        self.num_patients = 0
        # Индекс текущей редактируемой карточки
        self.current_index = 0
        # Сохраняем ссылку на созданный для страницы скроллбар, чтобы удалять его при смене страниц
        self.current_scrollbar = None
        self.setup_background()
        self.setup_language_selection()

    def setup_background(self):
        """Настройка фона с изображением"""
        self.canvas = tk.Canvas(self.root, width=800, height=600)
        self.canvas.pack(fill="both", expand=True)
        
        try:
            img = Image.open("background.jpg")
            img = img.resize((800, 600), Image.Resampling.LANCZOS)
            self.background_img = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor="nw", image=self.background_img)
        except Exception as e:
            print(f"Ошибка загрузки фона: {e}")
            self.canvas.config(bg="gray")

    def setup_language_selection(self):
        """Окно выбора языка"""
        self.clear_window()
        frame = ttk.Frame(self.canvas, padding="10")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ttk.Label(frame, text="Select language / Выберите язык / Sélectionnez la langue:").grid(row=0, column=0, columnspan=2, pady=10)
        langs = ['ru', 'en', 'fr']
        for i, lang in enumerate(langs):
            ttk.Radiobutton(frame, text=lang.upper(), variable=self.lang, value=lang, command=self.show_main_form).grid(row=i+1, column=0, sticky="w", padx=5)
        ttk.Button(frame, text="Continue / Продолжить / Continuer", command=self.show_main_form).grid(row=len(langs)+1, column=0, columnspan=2, pady=10)
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

    def clear_window(self):
        """Очистка динамического содержимого экрана, сохраняя фон"""
        # 1. Удаляем предыдущий скроллбар, если он был
        if self.current_scrollbar and self.current_scrollbar.winfo_exists():
            self.current_scrollbar.destroy()
            self.current_scrollbar = None

        # 2. Удаляем все canvas-объекты с тегом "form" (основной контент страницы)
        self.canvas.delete("form")

        # 3. Подчищаем возможные фреймы, «забытые» в корне
        for widget in self.root.winfo_children():
            if widget is not self.canvas and not isinstance(widget, tk.Menu):
                widget.destroy()

        # 4. Удаляем виджеты, помещённые внутрь canvas методом place/pack
        for child in self.canvas.winfo_children():
            child.destroy()

    # -----------------------------------------------------------------
    # Внутренняя служебная функция для генерации прокручиваемой области
    # -----------------------------------------------------------------
    def _create_scroll_area(self):
        """Создаёт на canvas область с вертикальной прокруткой и возвращает внутренний Frame"""
        # Сначала очищаем возможный предыдущий контент
        self.clear_window()

        # Создаём скроллбар, закрепляем его справа
        self.current_scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.current_scrollbar.place(relx=0.98, rely=0.5, relheight=0.8, anchor="e")
        self.canvas.configure(yscrollcommand=self.current_scrollbar.set)

        # Внутренний фрейм, который будет прокручиваться
        frame = ttk.Frame(self.canvas)

        # При изменении размеров фрейма обновляем scrollregion, а также
        # подгоняем ширину окна под ширину canvas, чтобы содержимое
        # занимало всё доступное пространство.
        def _on_frame_config(e):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
            self.canvas.itemconfigure("form", width=self.canvas.winfo_width())

        frame.bind("<Configure>", _on_frame_config)

        # Создаём окно на canvas и помечаем тегом «form» для дальнейшего удаления
        self.canvas.create_window((0, 0), window=frame, anchor="nw", tags="form")
        return frame

    def show_main_form(self):
        """Основная форма для ввода количества пациентов"""
        self.clear_window()
        self.patients = []  # Полное обнуление данных о пациентах при новой сессии
        self.current_index = 0
        lang = self.lang.get()
        
        scrollable_frame = self._create_scroll_area()
        
        ttk.Label(scrollable_frame, text=translate("Введите количество пациентов (целое положительное число): ", lang)).grid(row=0, column=0, columnspan=2, pady=5)
        self.num_patients_entry = ttk.Entry(scrollable_frame)
        self.num_patients_entry.grid(row=1, column=0, columnspan=2, pady=5)
        
        ttk.Button(scrollable_frame, text=translate("Далее", lang), command=lambda: self.show_patient_form(0)).grid(row=2, column=0, columnspan=2, pady=10)
        
        self.result_text = scrolledtext.ScrolledText(scrollable_frame, height=10, width=60)
        self.result_text.grid(row=3, column=0, columnspan=2, pady=10)

    def show_patient_form(self, index=0):
        """Форма для ввода/редактирования данных пациента по указанному индексу"""
        self.current_index = index
        lang = self.lang.get()
        
        # Читаем количество пациентов из поля ТОЛЬКО при первом открытии карточки,
        # чтобы избежать ошибки доступа к уже уничтоженному виджету.
        if index == 0:
            try:
                self.num_patients = int(self.num_patients_entry.get())
                if self.num_patients <= 0:
                    messagebox.showerror("Error", translate("Ошибка: введите число больше нуля.", lang))
                    return
            except (ValueError, AttributeError):
                messagebox.showerror("Error", translate("Ошибка: нужно ввести целое число.", lang))
                return

        self.clear_window()
        self.current_patient = {}
        
        scrollable_frame = self._create_scroll_area()
        
        ttk.Label(scrollable_frame, text=f"{translate('Пациент', lang)} {index + 1} of {self.num_patients}").grid(row=0, column=0, columnspan=2, pady=5)
        
        ttk.Label(scrollable_frame, text=translate("ФИО пациента (текст): ", lang)).grid(row=1, column=0, sticky="w", pady=5)
        self.name_entry = ttk.Entry(scrollable_frame, width=40)
        self.name_entry.grid(row=1, column=1, pady=5)
        
        ttk.Label(scrollable_frame, text=translate("Возраст пациента (целое число): ", lang)).grid(row=2, column=0, sticky="w", pady=5)
        self.age_entry = ttk.Entry(scrollable_frame, width=40)
        self.age_entry.grid(row=2, column=1, pady=5)
        
        ttk.Label(scrollable_frame, text=translate("Пол пациента (М/Ж): ", lang)).grid(row=3, column=0, sticky="w", pady=5)
        self.gender_entry = ttk.Entry(scrollable_frame, width=40)
        self.gender_entry.grid(row=3, column=1, pady=5)
        
        ttk.Label(scrollable_frame, text=translate("Доступные диагнозы:", lang)).grid(row=4, column=0, sticky="w", pady=5)
        self.disease_var = tk.StringVar()
        disease_list = list(DISEASES_TRANSLATED.keys())
        disease_names = [get_disease_name(d, lang) for d in disease_list]
        self.disease_combo = ttk.Combobox(scrollable_frame, textvariable=self.disease_var, values=disease_names, width=37)
        self.disease_combo.grid(row=4, column=1, pady=5)
        self.disease_combo.bind("<<ComboboxSelected>>", self.update_test_fields)
        
        ttk.Label(scrollable_frame, text=translate("Анамнез (свободный текст): ", lang)).grid(row=5, column=0, sticky="w", pady=5)
        self.anamnesis_entry = tk.Text(scrollable_frame, height=3, width=40)
        self.anamnesis_entry.grid(row=5, column=1, pady=5)
        
        self.test_frame = ttk.Frame(scrollable_frame)
        self.test_frame.grid(row=6, column=0, columnspan=2, pady=10)
        
        # ---------------------------------------------------------
        # Если мы редактируем уже сохранённую карточку — заполняем
        # поля введёнными ранее значениями для удобства пользователя.
        # ---------------------------------------------------------
        if index < len(self.patients):
            p = self.patients[index]
            self.name_entry.insert(0, p["name"])
            self.age_entry.insert(0, str(p["age"]))
            self.gender_entry.insert(0, p["gender"])
            self.disease_var.set(p["disease"])
            # Обновляем тестовые поля под диагноз
            self.update_test_fields()
            # Заполняем анамнез
            self.anamnesis_entry.insert("1.0", p["anamnesis"])
        
        # Кнопки управления
        row_btn = 7
        ttk.Button(scrollable_frame, text=translate("Сохранить", lang), command=self.save_patient).grid(row=row_btn, column=0, pady=10, sticky="w")

        if self.current_index > 0:
            ttk.Button(scrollable_frame, text=translate("Назад", lang), command=self.go_back).grid(row=row_btn, column=1, pady=10, sticky="e")

    def update_test_fields(self, event=None):
        """Обновление полей для ввода тестов в зависимости от диагноза"""
        lang = self.lang.get()
        disease_name = self.disease_var.get()
        disease = get_disease_original(disease_name, lang)
        tests = TESTS_MAP.get(disease, [])
        
        for widget in self.test_frame.winfo_children():
            widget.destroy()
        self.test_entries = []
        
        for i, test in enumerate(tests):
            ttk.Label(self.test_frame, text=f"{test} ({translate('введите баллы через пробел', lang)}):").grid(row=i, column=0, sticky="w")
            entry = ttk.Entry(self.test_frame, width=40)
            entry.grid(row=i, column=1)
            self.test_entries.append((test, entry))

    def save_patient(self):
        """Сохранение данных пациента"""
        lang = self.lang.get()
        
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", translate("Ошибка: ФИО не может быть пустым.", lang))
            return
        
        try:
            age = int(self.age_entry.get())
            if age <= 0:
                messagebox.showerror("Error", translate("Ошибка: возраст должен быть положительным числом.", lang))
                return
        except ValueError:
            messagebox.showerror("Error", translate("Ошибка: нужно ввести целое число.", lang))
            return
        
        gender = validate_gender(self.gender_entry.get(), lang)
        if not gender:
            messagebox.showerror("Error", translate("Ошибка: введите \"М\" или \"Ж\".", lang))
            return
        
        disease_name = self.disease_var.get()
        disease = get_disease_original(disease_name, lang)
        if not disease:
            messagebox.showerror("Error", translate("Ошибка: выберите диагноз.", lang))
            return
        
        anamnesis = self.anamnesis_entry.get("1.0", tk.END).strip()
        
        test_scores = {}
        for test, entry in self.test_entries:
            raw = entry.get().strip()
            try:
                scores = list(map(float, raw.split()))
                if not scores:
                    raise ValueError
                calculator = CALCULATORS.get(test)
                if calculator:
                    test_scores[test] = calculator(raw)
                else:
                    test_scores[test] = scores
            except (ValueError, IndexError):
                messagebox.showerror("Error", translate("Ошибка: неверный формат ввода. Попробуйте снова.", lang))
                return
        
        patient_data = {
            "name": name,
            "age": age,
            "gender": gender,
            "disease": disease_name,
            "anamnesis": anamnesis,
            "test_scores": test_scores
        }

        # Если редактируем уже существующую карточку – заменяем, иначе добавляем
        if self.current_index < len(self.patients):
            self.patients[self.current_index] = patient_data
        else:
            self.patients.append(patient_data)

        if self.current_index + 1 < self.num_patients:
            self.show_patient_form(self.current_index + 1)
        else:
            self.show_results()

    def show_results(self):
        """Вывод результатов"""
        self.clear_window()
        lang = self.lang.get()
        
        scrollable_frame = self._create_scroll_area()
        
        result_text = scrolledtext.ScrolledText(scrollable_frame, height=15, width=60)
        result_text.grid(row=0, column=0, columnspan=2, pady=10)
        
        for idx, p in enumerate(self.patients, 1):
            result_text.insert(tk.END, f"{translate('Пациент', lang)} {idx}\n")
            for key, val in p.items():
                if key == "test_scores":
                    result_text.insert(tk.END, f"{key.capitalize()}:\n")
                    for test, score in val.items():
                        result_text.insert(tk.END, f"  {test}: {score}\n")
                else:
                    result_text.insert(tk.END, f"{key.capitalize()}: {val}\n")
            result_text.insert(tk.END, "\n")
        
        # --- UI для расчёта метрик выбранного пациента ---
        ttk.Label(scrollable_frame, text=translate("Выберите пациента для расчета метрик:", lang)).grid(row=1, column=0, sticky="w", pady=5)
        patient_names = [f"{translate('Пациент', lang)} {i+1}: {p['name']}" for i, p in enumerate(self.patients)]
        self.selected_patient_var = tk.StringVar()
        self.patient_combo = ttk.Combobox(scrollable_frame, textvariable=self.selected_patient_var, values=patient_names, state="readonly", width=40)
        self.patient_combo.grid(row=1, column=1, pady=5)

        ttk.Label(scrollable_frame, text=translate("Выберите метрики для расчета:", lang)).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)
        codes = ['1', '2', '3', '4', '5']
        names = ['среднее', 'σ', 'медиана', 'мин', 'макс']
        self.result_metric_vars = {c: tk.BooleanVar() for c in codes}
        for i, c in enumerate(codes):
            ttk.Checkbutton(scrollable_frame, text=f"{c} ({translate(names[i], lang)})", variable=self.result_metric_vars[c]).grid(row=3+i, column=0, columnspan=2, sticky="w", padx=5)

        ttk.Button(scrollable_frame, text=translate("Рассчитать метрики", lang), command=self.compute_metrics_for_current).grid(row=8, column=0, columnspan=2, pady=10)

        self.metric_result_text = scrolledtext.ScrolledText(scrollable_frame, height=10, width=60)
        self.metric_result_text.grid(row=9, column=0, columnspan=2, pady=10)

        ttk.Button(scrollable_frame, text=translate("Новая сессия", lang), command=self.setup_language_selection).grid(row=10, column=0, columnspan=2, pady=10)

    def compute_metrics_for_current(self):
        """Вычисление метрик для выбранного пациента на экране результатов"""
        lang = self.lang.get()
        idx = self.patient_combo.current()
        if idx == -1:
            messagebox.showerror("Error", translate("Ошибка: выберите пациента.", lang))
            return

        selected = [code for code, var in self.result_metric_vars.items() if var.get()]
        if not selected:
            messagebox.showerror("Error", translate("Ошибка: выберите метрики.", lang))
            return

        patient = self.patients[idx]
        metrics = compute_selected_metrics(patient["test_scores"], lang, selected)
        patient["metrics"] = metrics  # сохраняем рассчитанные метрики

        self.metric_result_text.delete("1.0", tk.END)
        self.metric_result_text.insert(tk.END, f"{translate('Пациент', lang)} {idx+1}: {patient['name']}\n")
        for metric, value in metrics.items():
            self.metric_result_text.insert(tk.END, f"{metric}: {value}\n")

    def go_back(self):
        """Возврат к предыдущей карточке пациента"""
        if self.current_index > 0:
            self.show_patient_form(self.current_index - 1)

def get_disease_original(translated, lang):
    """Возвращает оригинальное название диагноза по переводу и языку"""
    for orig, langs in DISEASES_TRANSLATED.items():
        if langs.get(lang) == translated:
            return orig
    return translated

if __name__ == '__main__':
    root = tk.Tk()
    app = PatientApp(root)
    root.mainloop()