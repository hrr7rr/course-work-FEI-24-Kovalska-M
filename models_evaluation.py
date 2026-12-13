import json
from datetime import datetime
from pathlib import Path
from evaluation_functions import (
    load_references, load_times, load_predictions,
    evaluate_one, summarize_model,
)

# правильна структура JSON
ROOT = Path(__file__).resolve().parent

SCHEMAS = {
    "birth": json.loads(
        (ROOT / "schemas" / "birth_schema.json").read_text(encoding="utf-8")
    ),
    "marriage": json.loads(
        (ROOT / "schemas" / "marriage_schema.json").read_text(encoding="utf-8")
    ),
    "death": json.loads(
        (ROOT / "schemas" / "death_schema.json").read_text(encoding="utf-8")
    ),
}

def main():
    root = Path(__file__).resolve().parent
    correct_folder = root / "ground_truth"
    models_folder = root / "json_results"
    result_folder = root / "evaluation_results"
    only_model = None

    sections = ("names", "details", "dates", "house_number")
    count_names = (
        "char_errors", "char_reference", "word_errors", "word_reference",
        "tp", "fp", "fn", "correct_placement",
    )

    if not correct_folder.is_dir():
        raise SystemExit("Не знайдено папку ground_truth поруч із програмою")
    if not models_folder.is_dir():
        raise SystemExit("Не знайдено папку json_results поруч із програмою")

    references = load_references(correct_folder, SCHEMAS)
    times = load_times(models_folder, SCHEMAS)

    # пошук папок з результатами моделей
    folders = []
    for folder in sorted(models_folder.iterdir()):
        if folder.is_dir() and (only_model is None or folder.name == only_model):
            folders.append(folder)

    if not folders:
        raise SystemExit("У json_results не знайдено моделей")

    result_folder.mkdir(exist_ok=True)
    models_output = result_folder / "models"
    models_output.mkdir(exist_ok=True)

    all_summaries = []
    all_files = []

    for folder in folders:
        print("\nМодель:", folder.name)
        predictions = load_predictions(folder)

        rows = []
        details = []
        for kind, name, reference in references:
            file_row, detail = evaluate_one(
                kind, name, reference, folder, predictions, times,
                SCHEMAS, sections, count_names,
            )
            rows.append(file_row)
            details.append(detail)

        by_type, overall = summarize_model(rows, details, count_names)

        # зберігання результатів у JSON
        report = {
            "model": folder.name,
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "summary": overall,
            "by_type": by_type,
            "files": details,
        }

        file_out = models_output / (folder.name + ".json")
        file_out.write_text(json.dumps(report, ensure_ascii=False, indent=4), encoding="utf-8")
        all_summaries.append({"model": folder.name, "summary": overall, "by_type": by_type})
        all_files.extend(details)

        print("Перевірено еталонів:", overall["records"])
        print("Валідних JSON моделі:", str(overall["valid_json"]) + "/" + str(overall["records"]))
        print("Повністю правильна схема:", str(overall["valid_schema"]) + "/" + str(overall["records"]))
        print("Правильний тип запису:", str(overall["correct_type"]) + "/" + str(overall["records"]))

        print("\n  Тип         CER      WER      A_struct  Precision  Recall     F1       Q")

        for kind in ("birth", "marriage", "death", "All"):
            if kind == "All":
                data = overall
            else:
                data = by_type[kind]

            print(f"  {kind:<10} {data['cer']:>7.2f}%  {data['wer']:>7.2f}%"
                  f"  {data['a_struct']:>7.2f}%   {data['precision']:>7.2f}%"
                  f"   {data['completeness']:>7.2f}%  {data['f1']:>7.2f}%  {data['q']:>7.2f}%")

        if overall["q_balanced_types"] is not None:
            print(f"\nQ зі збалансованою вагою типів: {overall['q_balanced_types']:.2f}%")
        else:
            print("\nQ зі збалансованою вагою типів: немає даних")

    # зберігання результатів у файли
    (result_folder / "summary.json").write_text(
        json.dumps(all_summaries, ensure_ascii=False, indent=4), encoding="utf-8")
    (result_folder / "problems_part.json").write_text(
        json.dumps(all_files, ensure_ascii=False, indent=4), encoding="utf-8")


if __name__ == "__main__":
    main()