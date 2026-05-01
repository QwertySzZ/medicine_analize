import uuid
import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session

from diseases import DISEASES_TRANSLATED, get_disease_name, get_disease_original
from translations import translate, validate_gender
from tests import compute_selected_metrics
from data import TESTS_MAP, CALCULATORS, SCALE_RANGES

app = Flask(__name__)
app.secret_key = 'isob-7x9q-2024'

SAVES_DIR = os.path.join(os.path.dirname(__file__), 'saves')
os.makedirs(SAVES_DIR, exist_ok=True)

_sessions = {}


def _get_data():
    sid = session.get('sid')
    if not sid or sid not in _sessions:
        sid = str(uuid.uuid4())
        session['sid'] = sid
        _sessions[sid] = {'lang': 'en', 'num_patients': 0, 'patients': []}
    return _sessions[sid]


def _range_error(test, value, lo, hi, lang):
    if lang == 'ru':
        return f"Ошибка: {test} = {value} выходит за допустимый диапазон [{lo}–{hi}]"
    elif lang == 'fr':
        return f"Erreur: {test} = {value} hors de la plage autorisée [{lo}–{hi}]"
    else:
        return f"Error: {test} = {value} is outside the valid range [{lo}–{hi}]"


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/set-lang', methods=['POST'])
def set_lang():
    data = _get_data()
    data['lang'] = request.form.get('lang', 'en')
    data['patients'] = []
    return redirect(url_for('main_form'))


@app.route('/main')
def main_form():
    data = _get_data()
    t = lambda k: translate(k, data['lang'])
    return render_template('main_form.html', t=t)


@app.route('/start', methods=['POST'])
def start():
    data = _get_data()
    lang = data['lang']
    t = lambda k: translate(k, lang)
    try:
        n = int(request.form['num_patients'])
        if n <= 0:
            raise ValueError
        data['num_patients'] = n
        data['patients'] = []
        return redirect(url_for('patient_form', index=0))
    except (ValueError, KeyError):
        return render_template('main_form.html', t=t,
                               error=t("Ошибка: нужно ввести целое число."),
                               num_val=request.form.get('num_patients', ''))


@app.route('/patient/<int:index>', methods=['GET'])
def patient_form(index):
    data = _get_data()
    lang = data['lang']
    t = lambda k: translate(k, lang)

    if index >= data['num_patients']:
        return redirect(url_for('results'))

    disease_names = [get_disease_name(d, lang) for d in DISEASES_TRANSLATED]
    existing = data['patients'][index] if index < len(data['patients']) else None

    tests = []
    if existing:
        orig = get_disease_original(existing['disease'], lang)
        tests = TESTS_MAP.get(orig, [])

    return render_template('patient_form.html',
                           t=t, lang=lang,
                           index=index,
                           num_patients=data['num_patients'],
                           disease_names=disease_names,
                           existing=existing,
                           tests=tests,
                           scale_ranges=SCALE_RANGES,
                           form_values={})


@app.route('/patient/<int:index>', methods=['POST'])
def save_patient(index):
    data = _get_data()
    lang = data['lang']
    t = lambda k: translate(k, lang)

    def form_error(msg):
        disease_names = [get_disease_name(d, lang) for d in DISEASES_TRANSLATED]
        existing = data['patients'][index] if index < len(data['patients']) else None
        disease_name = request.form.get('disease', '')
        orig = get_disease_original(disease_name, lang)
        tests = TESTS_MAP.get(orig, [])
        return render_template('patient_form.html',
                               t=t, lang=lang,
                               index=index,
                               num_patients=data['num_patients'],
                               disease_names=disease_names,
                               existing=existing,
                               tests=tests,
                               scale_ranges=SCALE_RANGES,
                               form_values=request.form,
                               error=msg)

    name = request.form.get('name', '').strip()
    if not name:
        return form_error(t("Ошибка: ФИО не может быть пустым."))

    try:
        age = int(request.form.get('age', ''))
        if age <= 0:
            raise ValueError
    except ValueError:
        return form_error(t("Ошибка: возраст должен быть положительным числом."))

    gender = validate_gender(request.form.get('gender', ''), lang)
    if not gender:
        return form_error(t('Ошибка: введите "М" или "Ж".'))

    disease_name = request.form.get('disease', '')
    disease_orig = get_disease_original(disease_name, lang)
    if not disease_orig:
        return form_error(t("Ошибка: выберите диагноз."))

    anamnesis = request.form.get('anamnesis', '').strip()

    tests = TESTS_MAP.get(disease_orig, [])
    test_scores = {}
    for test in tests:
        raw = request.form.get(f'test_{test}', '').strip()
        try:
            scores = list(map(float, raw.split()))
            if not scores:
                raise ValueError
            calculator = CALCULATORS.get(test)
            result = calculator(raw) if calculator else scores
        except (ValueError, IndexError):
            return form_error(t("Ошибка: неверный формат ввода. Попробуйте снова."))

        if test in SCALE_RANGES and isinstance(result, (int, float)):
            lo, hi = SCALE_RANGES[test]
            if not (lo <= result <= hi):
                return form_error(_range_error(test, result, lo, hi, lang))

        test_scores[test] = result

    patient = {
        'name': name, 'age': age, 'gender': gender,
        'disease': disease_name, 'anamnesis': anamnesis,
        'test_scores': test_scores,
    }

    if index < len(data['patients']):
        data['patients'][index] = patient
    else:
        data['patients'].append(patient)

    next_idx = index + 1
    if next_idx < data['num_patients']:
        return redirect(url_for('patient_form', index=next_idx))
    return redirect(url_for('results'))


@app.route('/get-tests')
def get_tests():
    lang = request.args.get('lang', 'en')
    disease_name = request.args.get('disease', '')
    orig = get_disease_original(disease_name, lang)
    tests = TESTS_MAP.get(orig, [])
    hint = translate('введите баллы через пробел', lang)
    ranges = {test: list(SCALE_RANGES[test]) if test in SCALE_RANGES else None for test in tests}
    return json.dumps({'tests': tests, 'hint': hint, 'ranges': ranges})


@app.route('/results')
def results():
    data = _get_data()
    lang = data['lang']
    t = lambda k: translate(k, lang)
    metric_codes = [('1', 'среднее'), ('2', 'σ'), ('3', 'медиана'), ('4', 'мин'), ('5', 'макс')]
    saved = request.args.get('saved') == '1'
    return render_template('results.html',
                           t=t, lang=lang,
                           patients=data['patients'],
                           metric_codes=metric_codes,
                           saved=saved)


@app.route('/metrics', methods=['POST'])
def compute_metrics():
    data = _get_data()
    lang = data['lang']
    idx = int(request.form.get('patient_idx', '-1'))
    selected = request.form.getlist('metrics')
    if 0 <= idx < len(data['patients']) and selected:
        patient = data['patients'][idx]
        patient['metrics'] = compute_selected_metrics(patient['test_scores'], lang, selected)
    return redirect(url_for('results') + '#metrics')


@app.route('/save', methods=['POST'])
def save_session():
    data = _get_data()
    patients = data['patients']
    if not patients:
        return redirect(url_for('results'))

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{timestamp}.json"
    filepath = os.path.join(SAVES_DIR, filename)

    save_data = {
        'timestamp': datetime.now().isoformat(),
        'lang': data['lang'],
        'patients': patients,
    }
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)

    return redirect(url_for('results') + '?saved=1')


@app.route('/saved')
def saved_list():
    data = _get_data()
    lang = data['lang']
    t = lambda k: translate(k, lang)

    files = []
    for filename in sorted(os.listdir(SAVES_DIR), reverse=True):
        if not filename.endswith('.json'):
            continue
        filepath = os.path.join(SAVES_DIR, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                sd = json.load(f)
            files.append({
                'filename': filename,
                'timestamp': sd.get('timestamp', '')[:16].replace('T', ' '),
                'patient_count': len(sd.get('patients', [])),
                'lang': sd.get('lang', '?'),
            })
        except Exception:
            pass

    return render_template('saved.html', t=t, lang=lang, files=files)


@app.route('/load/<filename>')
def load_session(filename):
    safe = os.path.basename(filename)
    if not safe.endswith('.json'):
        return redirect(url_for('saved_list'))
    filepath = os.path.join(SAVES_DIR, safe)
    if not os.path.exists(filepath):
        return redirect(url_for('saved_list'))

    with open(filepath, 'r', encoding='utf-8') as f:
        sd = json.load(f)

    data = _get_data()
    data['lang'] = sd.get('lang', 'en')
    data['patients'] = sd.get('patients', [])
    data['num_patients'] = len(data['patients'])

    return redirect(url_for('results'))


@app.route('/delete/<filename>', methods=['POST'])
def delete_save(filename):
    safe = os.path.basename(filename)
    if safe.endswith('.json'):
        filepath = os.path.join(SAVES_DIR, safe)
        if os.path.exists(filepath):
            os.remove(filepath)
    return redirect(url_for('saved_list'))


@app.route('/back/<int:index>')
def go_back(index):
    if index > 0:
        return redirect(url_for('patient_form', index=index - 1))
    return redirect(url_for('main_form'))


@app.route('/reset')
def reset():
    sid = session.get('sid')
    if sid and sid in _sessions:
        del _sessions[sid]
    session.clear()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
