# tests.py

from statistics import mean, stdev, median
from translations import translate
from data import TESTS_MAP, CALCULATORS

def collect_test_scores(lang, disease):
    """Запрашивает баллы для тестов, соответствующих диагнозу."""
    test_scores = {}
    tests = TESTS_MAP.get(disease, [])
    
    if not tests:
        print(translate("Ошибка: для данного диагноза нет тестов.", lang))
        return test_scores

    print(f"\n{translate('Введите баллы для тестов:', lang)}")
    for test in tests:
        while True:
            try:
                prompt = f"{test} ({translate('введите баллы через пробел', lang)}): "
                raw = input(prompt).strip()
                scores = list(map(float, raw.split()))
                if scores:
                    calculator = CALCULATORS.get(test)
                    if calculator:
                        try:
                            test_scores[test] = calculator(raw)
                        except (ValueError, IndexError):
                            raise ValueError
                    else:
                        test_scores[test] = scores
                    break
                else:
                    raise ValueError
            except ValueError:
                print(translate("Ошибка: неверный формат ввода. Попробуйте снова.", lang))
    
    return test_scores

def compute_selected_metrics(scores, lang, selected_metrics):
    """Вычисляет выбранные метрики для результатов тестов."""
    # Собираем все числовые значения из test_scores
    all_scores = []
    for test_scores in scores.values():
        if isinstance(test_scores, (int, float)):
            all_scores.append(test_scores)
        elif isinstance(test_scores, list):
            all_scores.extend(test_scores)

    if not all_scores or not selected_metrics:
        return {}

    results = {}
    for s in selected_metrics:
        if s == '1':
            results[translate("среднее", lang)] = round(mean(all_scores), 2)
        elif s == '2':
            if len(all_scores) > 1:
                results["σ"] = round(stdev(all_scores), 2)
            else:
                results["σ"] = "n/a"
        elif s == '3':
            results[translate("медиана", lang)] = round(median(all_scores), 2)
        elif s == '4':
            results[translate("мин", lang)] = min(all_scores)
        elif s == '5':
            results[translate("макс", lang)] = max(all_scores)
    return results