import requests
import base64
import json
import csv
import os
import time
from datetime import datetime
from pathlib import Path

from prompts.general_prompt import GENERAL_PROMPT
from prompts.birth_prompt import BIRTH_PROMPT
from prompts.marriage_prompt import MARRIAGE_PROMPT
from prompts.death_prompt import DEATH_PROMPT

api_key = "..."

model = "gemini-3.1-flash-lite"

input_folder = "images_for_test"
output_folder = ("json_results/gemini-3.1-flash-lite")

record_types = ["birth", "marriage", "death"]
record_types_prompts = {
    "birth": BIRTH_PROMPT,
    "marriage": MARRIAGE_PROMPT,
    "death": DEATH_PROMPT
}

schemas_folder = Path("schemas")

record_types_schemas = {
    "birth": schemas_folder / "birth_schema.json",
    "marriage": schemas_folder / "marriage_schema.json",
    "death": schemas_folder / "death_schema.json"
}

pause_seconds = 7
max_attempts = 3
force_reprocess = False

experiment_folder = output_folder
if force_reprocess:
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    experiment_folder = os.path.join(output_folder, "run_" + run_id)
os.makedirs(experiment_folder, exist_ok=True)

csv_path = os.path.join(experiment_folder, "statistics.csv")
csv_columns = ["model", "record_type", "image", "status", "attempt_count",
               "total_api_seconds", "successful_api_seconds", "error"]
if not os.path.exists(csv_path):
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=csv_columns)
        writer.writeheader()

processed = 0
skipped = 0
failed_images = []
last_api_finished = None
stop_due_to_limit = False

for record_type in record_types:

    type_specific_prompt = record_types_prompts[record_type]

    schema = record_types_schemas[record_type].read_text(
        encoding="utf-8"
    )

    type_specific_prompt = type_specific_prompt.replace(
        "{schema}", schema
    )

    prompt = (
            GENERAL_PROMPT
            + "\n\nRecord type: " + record_type
            + "\n\n" + type_specific_prompt
    )

    if stop_due_to_limit:
        break
    folder = os.path.join(input_folder, record_type)
    result_folder = os.path.join(experiment_folder, record_type)
    os.makedirs(result_folder, exist_ok=True)

    if not os.path.isdir(folder):
        print("Не знайдено папку:", folder)
        continue

    for image_name in sorted(os.listdir(folder)):
        if stop_due_to_limit:
            break
        if not image_name.lower().endswith((".png", ".jpg", ".jpeg")):
            continue

        image_path = os.path.join(folder, image_name)
        name = os.path.splitext(image_name)[0]
        json_path = os.path.join(result_folder, name + ".json")

        if not force_reprocess and os.path.exists(json_path):
            print("Уже оброблено:", record_type, image_name)
            skipped += 1
            continue

        with open(image_path, "rb") as file:
            image = base64.b64encode(file.read()).decode("utf-8")
        mime_type = "image/png" if image_name.lower().endswith(".png") else "image/jpeg"

        print("\nМодель:", model)
        print("Тип запису:", record_type)
        print("Зображення:", image_name)

        attempts = []
        success = False
        error_message = None
        total_api_seconds = 0.0
        successful_api_seconds = None

        for attempt in range(1, max_attempts + 1):
            if last_api_finished is not None:
                remaining = pause_seconds - (time.perf_counter() - last_api_finished)
                if remaining > 0:
                    print("Пауза:", round(remaining, 1), "с")
                    time.sleep(remaining)

            sent_at = datetime.now().astimezone().isoformat()
            started = time.perf_counter()
            http_status = None
            response_data = None
            api_error = None
            retryable = False

            try:
                print("Надсилаю запит", flush=True)
                response = requests.post(
                    url="https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": model,
                        "messages": [
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": prompt},
                                    {"type": "image_url", "image_url": {
                                        "url": f"data:{mime_type};base64,{image}"
                                    }}
                                ]
                            }
                        ],
                        "temperature": 0
                    },
                    timeout=180
                )
                http_status = response.status_code
                if http_status != 200:
                    print("HTTP:", http_status, response.text[:500])
                response.raise_for_status()
                response_data = response.json()
                print("Відповідь отримано", flush=True)
            except requests.exceptions.RequestException as error:
                api_error = str(error)
                error_message = "Помилка API: " + api_error
                retryable = isinstance(error, (requests.exceptions.Timeout,
                                               requests.exceptions.ConnectionError))
                retryable = retryable or http_status in (500, 502, 503, 504)
                if http_status == 429:
                    stop_due_to_limit = True
                    error_message = "Ліміт. Обробку зупинено."
            except (ValueError, KeyError) as error:
                api_error = str(error)
                error_message = "Некоректна відповідь API: " + api_error
            finally:
                finished = time.perf_counter()
                received_at = datetime.now().astimezone().isoformat()
                last_api_finished = finished
                duration = round(finished - started, 3)
                total_api_seconds += duration

            info = {
                "number": attempt,
                "request_sent": sent_at,
                "response_received": received_at,
                "duration_seconds": duration,
                "http_status": http_status,
                "status": "error" if api_error else "received",
                "error": error_message if api_error else None
            }
            attempts.append(info)
            print("Спроба", attempt, "—", duration, "с")

            if api_error is not None:
                print(error_message)
                if retryable and attempt < max_attempts:
                    extra_wait = 30 if attempt == 1 else 60
                    print("Додаткове очікування:", extra_wait, "с")
                    time.sleep(extra_wait)
                    continue
                break

            try:
                choice = response_data["choices"][0]
                message = choice["message"]
                answer = message.get("content")
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError("content порожній або None; finish_reason=" +
                                     str(choice.get("finish_reason")))

                answer = answer.strip()
                if answer.startswith("```"):
                    first_newline = answer.find("\n")
                    if first_newline != -1:
                        answer = answer[first_newline + 1:]
                    if answer.rstrip().endswith("```"):
                        answer = answer.rstrip()[:-3].strip()

                data = json.loads(answer)
                if not isinstance(data, dict):
                    raise ValueError("Очікувався JSON-об'єкт, а не список або значення")
                if data.get("type") not in ("birth", "marriage", "death"):
                    raise ValueError("Неправильне або відсутнє поле type")

                with open(json_path, "w", encoding="utf-8") as file:
                    json.dump(data, file, ensure_ascii=False, indent=4)
                success = True
                successful_api_seconds = duration
                error_message = None
                info["status"] = "success"
                print("Збережено:", json_path)
                break
            except (ValueError, TypeError, KeyError, IndexError, OSError) as error:
                error_message = "Не вдалося прочитати JSON: " + str(error)
                info["status"] = "invalid_json"
                info["error"] = error_message
                print(error_message)
                if attempt < max_attempts:
                    print("Повторюю запит для цього зображення...")
                    continue
                break

        metadata = {
            "model": model,
            "record_type": record_type,
            "image": image_name,
            "status": "success" if success else "failed",
            "attempt_count": len(attempts),
            "total_api_seconds": round(total_api_seconds, 3),
            "successful_api_seconds": successful_api_seconds,
            "error": error_message
        }

        with open(csv_path, "a", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=csv_columns)
            writer.writerow(metadata)

        if success:
            processed += 1
        else:
            failed_images.append(record_type + "/" + image_name)
            print("Не вдалося обробити:", image_name)

print("\nОбробку завершено")
print("Успішно оброблено зараз:", processed)
print("Пропущено вже готових:", skipped)
print("Не вдалося обробити зараз:", len(failed_images))
for item in failed_images:
    print("-", item)
if stop_due_to_limit:
    print("Зупинено через ліміт. Запусти пізніше.")
print("Папка результатів:", experiment_folder)