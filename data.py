# data.py

TESTS_MAP = {
    'Инсульт': ['MRS', 'NIHSS', 'GCS', 'Wasserman', 'Barthel', 'FMA'],
    'ЧМТ': ['GCS', 'MAS', 'MTS', 'NDI', 'CNFDS', 'NBQ', 'Rivermead', 'Berg'],
    'Спинная травма': ['MRCS', 'MAS', 'MTS', 'Barthel', 'Rivermead', 'Berg'],
    'Церебральный паралич': ['MRCS', 'MAS', 'MTS', 'FMA', 'ModFMA', 'Barthel', 'SF36'],
    'Ампутация': ['MRCS', 'FMA', 'ARAT', 'Dexterity', 'MMT', 'Barthel'],
    'Неврологические заболевания': ['SF36', 'Barthel', 'FMA', 'MAS', 'MMT'],
    'Паралич и парезы': ['MRCS', 'MAS', 'MTS', 'Rivermead', 'Berg', 'MMT'],
    # Синдром Туретта: YGTSS — золотой стандарт (ESSTS 2021);
    # PUTS — самоотчёт о премониторных ощущениях; TS-CGI — глобальная оценка;
    # TODS — шкала расстройства Туретта; CY-BOCS — на частую коморбидность с ОКР;
    # SF36 — качество жизни.
    'Синдром Туретта': ['YGTSS', 'PUTS', 'TS_CGI', 'TODS', 'CY_BOCS', 'SF36']
}

CALCULATORS = {
    'MRS': lambda v: int(v) if v.strip().isdigit() else 0,
    'NIHSS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'GCS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'Wasserman': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'MRCS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'MAS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'MTS': lambda v: (float(v.split()[1]) - float(v.split()[0])) if len(v.split()) >= 2 else 0,
    'Barthel': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'FMA': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'ModFMA': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'ARAT': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'Dexterity': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'MMT': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'SF36': lambda v: (lambda vals: sum(vals) / len(vals) if vals else 0)(list(map(int, v.split()))) if v.strip() else 0,
    'NDI': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'CNFDS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'NBQ': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'Rivermead': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    'Berg': lambda v: sum(map(int, v.split())) if v.strip() else 0,

    # --- Синдром Туретта ---
    # YGTSS: Total Tic Score 0-50 (Motor 0-25 + Phonic 0-25) + Impairment 0-50 = 0-100
    # Ввод: ожидаем сумму всех пунктов через пробел.
    'YGTSS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    # PUTS: 9 пунктов по 1-4 балла, диапазон 9-36
    'PUTS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    # TS-CGI: один балл 1-7
    'TS_CGI': lambda v: int(v) if v.strip().isdigit() else 0,
    # TODS: сумма пунктов
    'TODS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
    # CY-BOCS: 10 пунктов по 0-4 балла, диапазон 0-40
    'CY_BOCS': lambda v: sum(map(int, v.split())) if v.strip() else 0,
}

# Диапазоны для валидации и интерпретации — полезно при расширении.
# Можно использовать для проверки корректности введённых баллов.
SCALE_RANGES = {
    'MRS': (0, 6),
    'NIHSS': (0, 42),
    'GCS': (3, 15),
    'Barthel': (0, 100),
    'FMA': (0, 226),
    'YGTSS': (0, 100),
    'PUTS': (9, 36),
    'TS_CGI': (1, 7),
    'CY_BOCS': (0, 40),
}
