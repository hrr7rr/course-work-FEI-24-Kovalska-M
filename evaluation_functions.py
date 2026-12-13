import csv
import json
import re
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path


def load_references(correct_folder, SCHEMAS): # читання еталонних JSON і перевірка назви та типу
    references = []
    seen_names = set()

    for file in sorted(correct_folder.rglob("*.json")):
        try:
            with file.open("r", encoding="utf-8-sig") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("JSON повинен починатися з об'єкта")
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
            raise SystemExit(f"Помилка еталона {file}: {error}")

        kind = data.get("type")
        if kind not in SCHEMAS:
            raise SystemExit(f"Невідомий тип запису у {file}: {kind}")

        # очищення назви файлу
        name = file.stem.lower()
        if name.endswith(".png"):
            name = name[:-4]
        name = re.sub(r"_[0-9a-f]{12}$", "", name)

        if (kind, name) in seen_names:
            raise SystemExit(f"Два еталони з однаковою назвою: {kind}/{name}")
        seen_names.add((kind, name))
        references.append((kind, name, data))

    if not references:
        raise SystemExit("У папці ground_truth немає JSON")
    return references


def load_times(models_folder, SCHEMAS): #збір тривалості запитів із statistics.csv
    times = {}

    for time_file in sorted(models_folder.rglob("statistics.csv")):

        # визначаємо модель за назвою папки
        parts = time_file.relative_to(models_folder).parts

        if len(parts) < 2:
            continue

        model = parts[0].lower()

        with open(time_file, "r", encoding="utf-8-sig", newline="") as f:
            csv_rows = list(csv.reader(f))

        header = []

        if csv_rows and "model" in [x.strip().lower() for x in csv_rows[0]]:
            header = [x.strip().lower() for x in csv_rows.pop(0)]

        for csv_row in csv_rows:
            try:
                if header:
                    item = dict(zip(header, csv_row))

                    kind = item.get("record_type", item.get("type", "")).strip().lower()
                    name = item.get("image", item.get("filename", item.get("file", "")))
                    status = item.get("status", "success").strip().lower()

                    seconds = item.get("total_api_seconds", item.get(
                        "total_seconds", item.get("elapsed_seconds", item.get("elapsed", ""))))
                else:
                    if len(csv_row) < 6:
                        continue

                    kind = csv_row[1].strip().lower()
                    name = csv_row[2]
                    status = csv_row[3].strip().lower()
                    seconds = csv_row[5]

                if kind not in SCHEMAS or status != "success":
                    continue

                name = Path(name.replace("\\", "/")).stem.lower()
                name = re.sub(r"_[0-9a-f]{12}$", "", name)

                seconds = float(seconds)

                if seconds >= 0:
                    times[(model, kind, name)] = seconds

            except (ValueError, TypeError, IndexError):
                continue
    return times


def load_predictions(folder): # пошук JSON-файлів результатів однієї моделі
    predictions = {}
    for file in sorted(folder.rglob("*.json")):
        if file.name == "experiment_config.json" or file.stem.endswith("_meta"):
            continue

        name = file.stem.lower()
        if name.endswith(".png"):
            name = name[:-4]
        name = re.sub(r"_[0-9a-f]{12}$", "", name)

        if name not in predictions:
            predictions[name] = []
        predictions[name].append(file)
    return predictions


def check_schema(kind, prediction, problem, SCHEMAS): # перевірка структури JSON за шаблоном SCHEMAS
    issues = []
    if problem is not None:
        issues.append(problem)
    else:
        to_check = [(SCHEMAS[kind], prediction, "")]
        while to_check:
            sample, value, path = to_check.pop()
            # У names.child, names.father тощо має бути або null або об'єкт із двома ключами: name і surname.
            if path.startswith("names.") and sample is None:
                if value is None:
                    continue
                if not isinstance(value, dict):
                    issues.append(path + ": очікується об'єкт людини або null")
                    continue
                if set(value) != {"name", "surname"}:
                    issues.append(path + ": ключі людини повинні бути name і surname")
                for person_key in ("name", "surname"):
                    person_value = value.get(person_key)
                    if person_value is not None and not isinstance(person_value, str):
                        issues.append(path + "." + person_key + ": очікується рядок або null")
                if value.get("name") is None and value.get("surname") is None:
                    issues.append(path + ": порожній об'єкт людини, має бути null")
                continue

            if isinstance(sample, dict):
                if not isinstance(value, dict):
                    issues.append(path + ": очікується JSON-об'єкт")
                    continue
                for key in sample:
                    if key not in value:
                        issues.append(path + "." + key + ": відсутній ключ")
                    else:
                        new_path = key if not path else path + "." + key
                        to_check.append((sample[key], value[key], new_path))
                for key in value:
                    if key not in sample:
                        issues.append(path + "." + key + ": зайвий ключ")
                continue

            if isinstance(sample, list):
                if not isinstance(value, list):
                    issues.append(path + ": очікується список []")
                    continue
                for index, person in enumerate(value):
                    person_path = path + "[" + str(index) + "]"
                    if person is None:
                        continue
                    if not isinstance(person, dict):
                        issues.append(person_path + ": очікується об'єкт людини або null")
                        continue
                    if set(person) != {"name", "surname"}:
                        issues.append(person_path + ": ключі людини повинні бути name і surname")
                    for person_key in ("name", "surname"):
                        person_value = person.get(person_key)
                        if person_value is not None and not isinstance(person_value, str):
                            issues.append(person_path + "." + person_key + ": очікується рядок або null")
                    if person.get("name") is None and person.get("surname") is None:
                        issues.append(person_path + ": порожній об'єкт людини, має бути null")
                continue

            if path == "type":
                if value != kind:
                    issues.append("type: очікується " + repr(kind))
                continue

            if value is not None:
                if path.startswith("dates.") and isinstance(value, str):
                    try:
                        if len(value) != 10 or date.fromisoformat(value).isoformat() != value:
                            issues.append(path + ": дата має бути YYYY-MM-DD")
                    except ValueError:
                        issues.append(path + ": неіснуюча дата")

                if path == "house_number" or path.startswith("house_number."):
                    valid = isinstance(value, str)
                elif path.startswith("details.age.") or path.endswith(".age"):
                    valid = isinstance(value, (str, int, float)) and not isinstance(value, bool)
                else:
                    valid = isinstance(value, str)
                if not valid:
                    issues.append(path + ": неправильний тип значення")

        if kind == "birth" and isinstance(prediction.get("transcription"), dict):
            for key in ("parentes_conditio", "patrini_nomen", "patrini_conditio"):
                value = prediction["transcription"].get(key)
                if isinstance(value, str) and "," in value:
                    issues.append("transcription." + key + ": заборонена кома")
    return issues


def count_text_errors(reference, prediction, count_names): # обчислення помилок для символів та слів CER і WER
    counts = {key: 0 for key in count_names}

    ref_text = reference.get("transcription")
    pred_text = prediction.get("transcription")
    if not isinstance(ref_text, dict):
        ref_text = {}
    if not isinstance(pred_text, dict):
        pred_text = {}

    for field in set(ref_text) | set(pred_text):
        expected = ref_text.get(field)
        actual = pred_text.get(field)

        for label, value in (("expected", expected), ("actual", actual)):
            if value is None:
                clean = ""
            elif isinstance(value, (dict, list)):
                clean = json.dumps(value, ensure_ascii=False, sort_keys=True)
            elif isinstance(value, bool):
                clean = str(value).lower()
            else:
                clean = " ".join(unicodedata.normalize("NFC", str(value)).split())
            if label == "expected":
                expected_text = clean
            else:
                actual_text = clean

        # підрахунок двічі: спочатку символи, потім слова
        for level in ("char", "word"):
            if level == "char":
                a = expected_text
                b = actual_text
                counts["char_reference"] += len(a)
            else:
                a = expected_text.split()
                b = actual_text.split()
                counts["word_reference"] += len(a)

            if len(a) < len(b):
                a, b = b, a
            previous = list(range(len(b) + 1))
            for i in range(1, len(a) + 1):
                current = [i]
                for j in range(1, len(b) + 1):
                    remove = previous[j] + 1
                    insert = current[j - 1] + 1
                    replace = previous[j - 1] + (a[i - 1] != b[j - 1])
                    current.append(min(remove, insert, replace))
                previous = current
            counts[level + "_errors"] += previous[-1]
    return counts


def get_facts(record, sections): #збірка всіх непорожніх фактів з JSON
    facts = Counter()
    to_visit = []

    for section in sections:
        to_visit.append((record.get(section), section, section))
    if isinstance(record.get("type"), str):
        value = " ".join(unicodedata.normalize("NFC", record["type"]).split())
        facts[("record_type", value)] += 1

    for section, node in record.items():
        if section not in (*sections, "transcription", "type"):
            to_visit.append((node, "extra_field", section))

    while to_visit:
        node, section, path = to_visit.pop()
        if node is None:
            continue
        if isinstance(node, dict):
            for key, value in node.items():
                new_path = path + "." + key if path else key
                to_visit.append((value, section, new_path))
            continue
        if isinstance(node, list):
            for index, value in enumerate(node):
                new_path = path + "[" + str(index) + "]"
                to_visit.append((value, section, new_path))
            continue

        if isinstance(node, bool):
            value = str(node).lower()
        else:
            value = " ".join(unicodedata.normalize("NFC", str(node)).split())
        if not value:
            continue

        if section == "names":
            if path.endswith(".name"):
                category = "given_name"
            elif path.endswith(".surname"):
                category = "surname"
            else:
                category = "other_name"
        elif section == "dates":
            category = "date"
        elif section == "house_number":
            category = "house_number"
        elif section == "details":
            field = path.split(".")[-1].lower()
            if "occupation" in field:
                category = "detail_occupation"
            elif field in ("sex", "sexus"):
                category = "detail_sex"
            elif "religio" in field or field == "religion":
                category = "detail_religion"
            elif "age" in path or field in ("years", "months", "days"):
                category = "detail_age"
            elif "origin" in field or "place" in field:
                category = "detail_place"
            elif "status" in field or "legitimacy" in field:
                category = "detail_status"
            else:
                category = "detail_other"
        else:
            category = "extra_field"

        facts[(category, value)] += 1
    return facts


def check_field_placement(reference, prediction, sections, counts): # підрахунок правильних значень у відповідних полях
    correct_placement = 0
    root_pairs = [(reference.get(section), prediction.get(section)) for section in sections]
    root_pairs.append((reference.get("type"), prediction.get("type")))

    for left_root, right_root in root_pairs:
        tasks = [(left_root, right_root, False)]
        matches = {}

        while tasks:
            left, right, ready = tasks.pop()
            pair_id = (id(left), id(right))

            if not ready:
                if left is None or right is None:
                    matches[pair_id] = 0
                    continue

                if isinstance(left, dict):
                    if not isinstance(right, dict):
                        matches[pair_id] = 0
                        continue
                    tasks.append((left, right, True))
                    for key, value in left.items():
                        tasks.append((value, right.get(key), False))
                    continue

                if isinstance(left, list):
                    if not isinstance(right, list) or not left or not right:
                        matches[pair_id] = 0
                        continue
                    tasks.append((left, right, True))
                    for a in left:
                        for b in right:
                            tasks.append((a, b, False))
                    continue

                # порівняння простих значень: ім'я, прізвище, дата...
                clean_values = []
                for item in (left, right):
                    if isinstance(item, (dict, list)):
                        text = json.dumps(item, ensure_ascii=False, sort_keys=True)
                    elif isinstance(item, bool):
                        text = str(item).lower()
                    else:
                        text = " ".join(unicodedata.normalize("NFC", str(item)).split())
                    clean_values.append(text)
                matches[pair_id] = int(clean_values[0] == clean_values[1]
                                       and bool(clean_values[0]))
                continue

            # перевірка всіх полів всередині JSON-об'єкта і підрахунок, скільки значень збіглося з еталоном
            if isinstance(left, dict):
                same_fields = 0
                for key, value in left.items():
                    same_fields += matches[(id(value), id(right.get(key)))]
                matches[pair_id] = same_fields
                continue

            # порівняння людей зі списку еталонного JSON із людьми зі списку JSON моделі та пошук хто кому відповідає
            matrix = []
            for left_person in left:
                row_weights = []
                for right_person in right:
                    row_weights.append(matches[(id(left_person), id(right_person))])
                matrix.append(row_weights)

            n = len(matrix)
            m = len(matrix[0])
            size = max(n, m)
            biggest = max(max(row) for row in matrix)

            # пошук як найкраще зіставити людей із двох списків, щоб отримати найбільшу кількість збігів
            cost = []
            for i in range(size):
                cost_row = []
                for j in range(size):
                    weight = matrix[i][j] if i < n and j < m else 0
                    cost_row.append(biggest - weight)
                cost.append(cost_row)

            u = [0] * (size + 1)
            v = [0] * (size + 1)
            p = [0] * (size + 1)
            way = [0] * (size + 1)

            for i in range(1, size + 1):
                p[0] = i
                j0 = 0
                minimum = [float("inf")] * (size + 1)
                used = [False] * (size + 1)

                while True:
                    used[j0] = True
                    i0 = p[j0]
                    delta = float("inf")
                    j1 = 0

                    for j in range(1, size + 1):
                        if not used[j]:
                            current_cost = cost[i0 - 1][j - 1] - u[i0] - v[j]
                            if current_cost < minimum[j]:
                                minimum[j] = current_cost
                                way[j] = j0
                            if minimum[j] < delta:
                                delta = minimum[j]
                                j1 = j

                    for j in range(size + 1):
                        if used[j]:
                            u[p[j]] += delta
                            v[j] -= delta
                        else:
                            minimum[j] -= delta
                    j0 = j1
                    if p[j0] == 0:
                        break

                while True:
                    j1 = way[j0]
                    p[j0] = p[j1]
                    j0 = j1
                    if j0 == 0:
                        break

            # Результат максимум збігів між людьми у цьому списку
            best = 0
            for j in range(1, size + 1):
                if 0 < p[j] <= n and j <= m:
                    best += matrix[p[j] - 1][j - 1]
            matches[pair_id] = best

        correct_placement += matches[(id(left_root), id(right_root))]
    counts["correct_placement"] = min(correct_placement, counts["tp"])


def find_differences(reference, prediction): # пошук відмінностей між еталоном і моделлю
    differences = []
    to_compare = [(reference, prediction, "")]
    while to_compare:
        left, right, path = to_compare.pop()

        if isinstance(left, dict) and isinstance(right, dict):
            for key in sorted(set(left) | set(right), reverse=True):
                new_path = path + "." + key if path else key
                to_compare.append((left.get(key), right.get(key), new_path))
            continue

        if isinstance(left, list) and isinstance(right, list):
            left_items = []
            right_items = []
            for item in left:
                if item is None:
                    value = ""
                elif isinstance(item, (dict, list)):
                    value = json.dumps(item, ensure_ascii=False, sort_keys=True)
                elif isinstance(item, bool):
                    value = str(item).lower()
                else:
                    value = " ".join(unicodedata.normalize("NFC", str(item)).split())
                left_items.append(value)
            for item in right:
                if item is None:
                    value = ""
                elif isinstance(item, (dict, list)):
                    value = json.dumps(item, ensure_ascii=False, sort_keys=True)
                elif isinstance(item, bool):
                    value = str(item).lower()
                else:
                    value = " ".join(unicodedata.normalize("NFC", str(item)).split())
                right_items.append(value)
            if sorted(left_items) != sorted(right_items):
                differences.append({
                    "field": path, "ground_truth": left, "prediction": right,
                })
            continue

        clean = []
        for item in (left, right):
            if item is None:
                value = ""
            elif isinstance(item, (dict, list)):
                value = json.dumps(item, ensure_ascii=False, sort_keys=True)
            elif isinstance(item, bool):
                value = str(item).lower()
            else:
                value = " ".join(unicodedata.normalize("NFC", str(item)).split())
            clean.append(value)
        if clean[0] != clean[1]:
            differences.append({
                "field": path, "ground_truth": left, "prediction": right,
            })
    return differences

# Порівняння одного еталону із результатом моделі
def evaluate_one(kind, name, reference, folder, predictions, times, SCHEMAS, sections, count_names):
    candidates = predictions.get(name, [])
    selected = None

    if len(candidates) == 1:
        selected = candidates[0]
    elif len(candidates) > 1:
        matches = []
        for file in candidates:
            parent_names = [x.lower() for x in file.relative_to(folder).parts[:-1]]
            if kind in parent_names:
                matches.append(file)
        if len(matches) == 1:
            selected = matches[0]

    problem = None
    if selected is None:
        if not candidates:
            problem = "файл відсутній"
        else:
            problem = "неоднозначна назва файлу"
        prediction = {}
    else:
        try:
            with selected.open("r", encoding="utf-8-sig") as f:
                prediction = json.load(f)
            if not isinstance(prediction, dict):
                problem = "JSON повинен бути об'єктом"
                prediction = {}
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            problem = str(error)
            prediction = {}

    issues = check_schema(kind, prediction, problem, SCHEMAS)

    if problem is not None:
        if not candidates:
            status = "missing_prediction"
        elif selected is None:
            status = "duplicate_prediction"
        else:
            status = "invalid_json"
    elif prediction.get("type") != kind:
        status = "wrong_type"
    elif issues:
        status = "schema_error"
    else:
        status = "ok"

    counts = count_text_errors(reference, prediction, count_names)

    expected_facts = get_facts(reference, sections)
    actual_facts = get_facts(prediction, sections)

    counts["tp"] = sum((expected_facts & actual_facts).values()) # TP правильні факти
    counts["fp"] = sum((actual_facts - expected_facts).values()) # FP вигадані факти
    counts["fn"] = sum((expected_facts - actual_facts).values()) # FN пропущені

    check_field_placement(reference, prediction, sections, counts)

    differences = find_differences(reference, prediction)

    seconds = times.get((folder.name.lower(), kind, name))
    file_row = {
        "model": folder.name,
        "type": kind,
        "file": name + ".json",
        "status": status,
        "json_valid": problem is None,
        "schema_valid": problem is None and not issues,
        "type_correct": prediction.get("type") == kind,
        "schema_issues": len(issues),
        "time_seconds": seconds,
        "counts": counts,
    }

    detail = {
        "model": folder.name,
        "type": kind,
        "file": name + ".json",
        "status": status,
        "scores": {},
        "counts": counts,
        "schema_issues": issues,
        "differences": differences,
    }

    return file_row, detail


def summarize_model(rows, details, count_names): # обчислення оцінки для файлів, типів та всієї моделі
    by_type = {}
    overall = {}

    groups = []
    for index, row in enumerate(rows):
        groups.append(("file", index, [row]))
    for kind in ("birth", "marriage", "death"):
        group_rows = [row for row in rows if row["type"] == kind]
        groups.append(("type", kind, group_rows))
    groups.append(("all", "all", rows))

    for group_level, group_name, group_rows in groups:
        total = {key: 0 for key in count_names}
        for row in group_rows:
            for key in count_names:
                total[key] += row["counts"][key]

        # CER кількість помилок в символах
        if total["char_reference"]:
            cer = 100 * total["char_errors"] / total["char_reference"]
        else:
            cer = 100.0 if total["char_errors"] else 0.0

        # WER кількість помилок в словах
        if total["word_reference"]:
            wer = 100 * total["word_errors"] / total["word_reference"]
        else:
            wer = 100.0 if total["word_errors"] else 0.0

        # Частка правильно розпізнаних символів і слів
        a_char = max(0.0, 100 - cer)
        a_word = max(0.0, 100 - wer)

        # Precision скільки фактів моделі правильні, не видумані
        if total["tp"] + total["fp"]:
            precision = 100 * total["tp"] / (total["tp"] + total["fp"])
        else:
            precision = 0.0

        # Recall показує повноту всієї потрібної інформації, яку модель змогла знайти, чи багато пропустила
        if total["tp"] + total["fn"]:
            recall = 100 * total["tp"] / (total["tp"] + total["fn"])
        else:
            recall = 0.0

        # F1 наскільки добре модель одночасно знаходить правильні факти й не пропускає їх
        if precision + recall:
            f1 = 2 * precision * recall / (precision + recall)
        else:
            f1 = 0.0

        # Structure чи записала модель знайдену інформацію в парвильні поля
        if total["tp"]:
            a_struct = 100 * total["correct_placement"] / total["tp"]
        else:
            a_struct = 0.0

        # Q загальна оцінка з коефіцієнтами
        q = 0.25 * a_char + 0.25 * a_word + 0.30 * a_struct + 0.20 * f1

        scores = {
            "cer": round(cer, 4),
            "wer": round(wer, 4),
            "a_char": round(a_char, 4),
            "a_word": round(a_word, 4),
            "a_struct": round(a_struct, 4),
            "precision": round(precision, 4),
            "completeness": round(recall, 4),
            "f1": round(f1, 4),
            "q": round(q, 4),
        }

        if group_level == "file":
            rows[group_name].update(scores)
            details[group_name]["scores"] = scores
            continue

        count_files = len(group_rows)
        valid_json = sum(row["json_valid"] for row in group_rows)
        valid_schema = sum(row["schema_valid"] for row in group_rows)
        correct_type = sum(row["type_correct"] for row in group_rows)
        time_values = [row["time_seconds"] for row in group_rows
                       if row["time_seconds"] is not None]

        if count_files:
            valid_json_percent = 100 * valid_json / count_files
            valid_schema_percent = 100 * valid_schema / count_files
            type_accuracy_percent = 100 * correct_type / count_files
        else:
            valid_json_percent = 0.0
            valid_schema_percent = 0.0
            type_accuracy_percent = 0.0

        result = dict(scores)
        result.update({
            "records": count_files,
            "valid_json": valid_json,
            "valid_schema": valid_schema,
            "correct_type": correct_type,
            "valid_json_percent": round(valid_json_percent, 4),
            "valid_schema_percent": round(valid_schema_percent, 4),
            "type_accuracy_percent": round(type_accuracy_percent, 4),
            "missing_model_files": sum(row["status"] == "missing_prediction"
                                       for row in group_rows),
            "mean_time_seconds": round(sum(time_values) / len(time_values), 4)
                                 if time_values else None,
            "counts": total,
        })

        if group_level == "type":
            by_type[group_name] = result
        else:
            overall = result

    # обчислення середнє Q за типами записів
    type_qs = [value["q"] for value in by_type.values() if value["records"] > 0]
    if type_qs:
        overall["q_balanced_types"] = round(sum(type_qs) / len(type_qs), 4)
    else:
        overall["q_balanced_types"] = None
    return by_type, overall