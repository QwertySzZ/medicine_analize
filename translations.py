TRANSLATIONS = {
    'en': {
        "Пациент": "Patient",
        "Введите количество пациентов (целое положительное число): ": "Enter number of patients (positive integer): ",
        "Ошибка: введите число больше нуля.": "Error: enter a number greater than zero.",
        "Ошибка: нужно ввести целое число.": "Error: you must enter an integer.",
        "ФИО пациента (текст): ": "Full name of the patient (text): ",
        "Ошибка: ФИО не может быть пустым.": "Error: name cannot be empty.",
        "Возраст пациента (целое число): ": "Age of the patient (integer): ",
        "Ошибка: возраст должен быть положительным числом.": "Error: age must be a positive number.",
        "Пол пациента (М/Ж): ": "Gender (M/F): ",
        "Ошибка: введите \"М\" или \"Ж\".": "Error: enter \"M\" or \"F\".",
        "Доступные диагнозы:": "Available diagnoses:",
        "Выберите диагноз по номеру: ": "Select diagnosis by number: ",
        "Ошибка: номер вне допустимого диапазона.": "Error: number out of range.",
        "Ошибка: нужно ввести номер.": "Error: number required.",
        "Ошибка: выберите диагноз.": "Error: please select a diagnosis.",
        "Ошибка: выберите пациента.": "Error: please select a patient.",
        "Ошибка: выберите метрики.": "Error: please select metrics.",
        "Анамнез (свободный текст): ": "Anamnesis (free text): ",
        "введите баллы через пробел": "enter scores separated by space",
        "Ошибка: неверный формат ввода. Попробуйте снова.": "Error: invalid input format. Try again.",
        "Выберите метрики для расчета: 1=среднее, 2=σ, 3=медиана, 4=мин, 5=макс": "Select metrics: 1=mean, 2=σ, 3=median, 4=min, 5=max",
        "Номера через пробел: ": "Enter numbers separated by space: ",
        "среднее": "mean",
        "медиана": "median",
        "мин": "min",
        "макс": "max",
        "Выберите метрики для расчета:": "Select metrics:",
        "Выберите пациента для расчета метрик:": "Select patient for metrics calculation:",
        "Рассчитать метрики": "Compute metrics",
        "Новая сессия": "New Session",
        "Сохранить": "Save",
        "Назад": "Back",
        "Далее": "Next",
        "Ошибка: для данного диагноза нет тестов.": "Error: no tests available for this diagnosis.",
        "Введите баллы для тестов:": "Enter scores for tests:"
    },
    'fr': {
        "Пациент": "Patient",
        "Введите количество пациентов (целое положительное число): ": "Entrez le nombre de patients (entier positif): ",
        "Ошибка: введите число больше нуля.": "Erreur: entrez un nombre supérieur à zéro.",
        "Ошибка: нужно ввести целое число.": "Erreur: vous devez entrer un entier.",
        "ФИО пациента (текст): ": "Nom complet du patient (texte): ",
        "Ошибка: ФИО не может быть пустым.": "Erreur: le nom ne peut pas être vide.",
        "Возраст пациента (целое число): ": "Âge du patient (entier): ",
        "Ошибка: возраст должен быть положительным числом.": "Erreur: l'âge doit être un nombre positif.",
        "Пол пациента (М/Ж): ": "Sexe (M/F): ",
        "Ошибка: введите \"М\" или \"Ж\".": "Erreur: entrez \"M\" ou \"F\".",
        "Доступные диагнозы:": "Diagnostics disponibles:",
        "Выберите диагноз по номеру: ": "Sélectionnez le diagnostic par numéro: ",
        "Ошибка: номер вне допустимого диапазона.": "Erreur: numéro hors plage.",
        "Ошибка: нужно ввести номер.": "Erreur: numéro requis.",
        "Ошибка: выберите диагноз.": "Erreur: veuillez sélectionner un diagnostic.",
        "Ошибка: выберите пациента.": "Erreur: veuillez sélectionner un patient.",
        "Ошибка: выберите метрики.": "Erreur: veuillez sélectionner des métriques.",
        "Анамнез (свободный текст): ": "Anamnèse (texte libre): ",
        "введите баллы через пробел": "entrez les scores séparés par un espace",
        "Ошибка: неверный формат ввода. Попробуйте снова.": "Erreur: format d'entrée invalide. Réessayez.",
        "Выберите метрики для расчета: 1=среднее, 2=σ, 3=медиана, 4=мин, 5=макс": "Choisissez les métriques: 1=moyenne, 2=σ, 3=médiane, 4=min, 5=max",
        "Номера через пробел: ": "Entrez les numéros séparés par un espace: ",
        "среднее": "moyenne",
        "медиана": "médiane",
        "мин": "min",
        "макс": "max",
        "Выберите метрики для расчета:": "Sélectionnez les métriques:",
        "Выберите пациента для расчета метрик:": "Choisissez le patient pour le calcul des métriques:",
        "Рассчитать метрики": "Calculer les métriques",
        "Новая сессия": "Nouvelle session",
        "Сохранить": "Enregistrer",
        "Назад": "Retour",
        "Далее": "Suivant",
        "Ошибка: для данного диагноза нет тестов.": "Erreur: aucun test disponible pour ce diagnostic.",
        "Введите баллы для тестов:": "Entrez les scores pour les tests:"
    },
    'ru': {}  # Русский — базовый язык, переводы не нужны
}


def translate(text: str, lang: str) -> str:
    """Перевод строки на заданный язык"""
    return TRANSLATIONS.get(lang, {}).get(text, text)


GENDER_INPUTS = {
    'ru': {'М': 'М', 'Ж': 'Ж'},
    'en': {'M': 'M', 'F': 'F'},
    'fr': {'M': 'M', 'F': 'F'}
}


def validate_gender(input_value, lang):
    allowed = GENDER_INPUTS.get(lang, {})
    upper_input = input_value.upper()
    return allowed.get(upper_input, None)
