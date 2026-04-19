# diseases.py

DISEASES_TRANSLATED = {
    'Инсульт': {'en': 'Stroke', 'fr': 'AVC'},
    'ЧМТ': {'en': 'TBI', 'fr': 'TCC'},
    'Спинная травма': {'en': 'Spinal Injury', 'fr': 'Lésion spinale'},
    'Церебральный паралич': {'en': 'Cerebral Palsy', 'fr': 'Paralysie cérébrale'},
    'Ампутация': {'en': 'Amputation', 'fr': 'Amputation'},
    'Неврологические заболевания': {'en': 'Neurological Disorders', 'fr': 'Maladies neurologiques'},
    'Паралич и парезы': {'en': 'Paralysis and Paresis', 'fr': 'Paralysie et parésie'},
    'Синдром Туретта': {'en': 'Tourette Syndrome', 'fr': 'Syndrome de Tourette'}
}


def get_disease_name(original: str, lang: str) -> str:
    """Возвращает перевод диагноза по оригинальному названию и языку"""
    return DISEASES_TRANSLATED.get(original, {}).get(lang, original)


def get_disease_original(translated: str, lang: str) -> str:
    """Возвращает оригинальное название диагноза по переводу и языку"""
    for orig, langs in DISEASES_TRANSLATED.items():
        if langs.get(lang) == translated:
            return orig
    # Если пришло оригинальное русское название (например, когда lang='ru')
    if translated in DISEASES_TRANSLATED:
        return translated
    return translated


def list_diseases(lang: str) -> list[str]:
    """Возвращает список диагнозов на заданном языке"""
    return [get_disease_name(d, lang) for d in DISEASES_TRANSLATED]
