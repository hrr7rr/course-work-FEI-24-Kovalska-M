
# 📘 Дослідження та порівняння нейромережевих моделей для розпізнавання і структурування рукописних записів метричних книг

Програмне забезпечення для розпізнавання, структурування та оцінювання результатів опрацювання рукописних метричних записів мультимодальними нейронними мережами.

---

## 👤 Автор

- **ПІБ:** Ковальська М. Ю.
- **Група:** ФЕІ-24
- **Керівник:** асистент Парубочий В. О.
- **Рік виконання:** 2026

---

## 📌 Загальна інформація

- **Тип проєкту:** дослідницьке програмне забезпечення
- **Мова програмування:** Python
- **Бібліотеки:** PyMuPDF, Pillow, OpenCV, NumPy, requests
- **Формати даних:** PDF, PNG, JSON, CSV
- **API-сервіси:** Gemini API, Kilo Gateway API

Дослідження проведено на основі цифрової копії метричної книги сіл Накваша та Тетильківці Бродського повіту за 1847–1855 роки.

Тестовий набір містить 60 рукописних записів латинською мовою, по 20 записів про народження, шлюб і смерть.

### Досліджувані моделі

- dots-3-note-preview
- Gemini 3.1 Flash-Lite
- Gemini 3.5 Flash-Lite
- Gemini 3.8 Flash
- Gemma 4 31B IT

---

## 🧠 Опис функціоналу

- Перетворення сторінок PDF-файлу на растрові зображення.
- Поділ книжкових розворотів на окремі сторінки.
- Автоматичне визначення меж метричних записів.
- Формування зображень окремих записів із заголовками таблиць.
- Розпізнавання рукописного тексту мультимодальними моделями.
- Вилучення та структурування інформації відповідно до розроблених JSON-шаблонів.
- Збереження відповідей моделей та статистики API-запитів.
- Порівняння отриманих результатів з еталонними даними.
- Обчислення показників CER, WER, Precision, Recall, F1, точності структурування та інтегральної оцінки якості.
- Формування звітів з результатами оцінювання.

---

## 🧱 Опис структури проєкту

| Каталог / файл | Призначення |
|---|---|
| `input/` | Вхідний PDF-файл метричної книги |
| `pages/` | Зображення окремих сторінок |
| `fragments/` | Результати сегментації метричних записів |
| `images_for_test/` | Тестовий набір із 60 зображень |
| `schemas/` | JSON-шаблони метричних записів |
| `prompts/` | Текстові інструкції для моделей |
| `ground_truth/` | Еталонні транскрипції та структуровані дані |
| `json_results/` | Відповіді мультимодальних моделей і статистика запитів |
| `evaluation_results/` | Результати оцінювання моделей |
| `evaluation_functions.py` | Функції для обчислення показників якості |
| `models_evaluation.py` | Організація процесу оцінювання |
| `README.md` | Опис проєкту та інструкція із запуску |
| `requirements.txt` | Перелік необхідних бібліотек |
| `main.py` | Перетворення PDF-файлу на зображення та поділ книжкових розворотів |
| `fragment_cropp.py` | Сегментація сторінок на окремі метричні записи |
| `dots-3-note-preview.py` | Взаємодія з моделлю dots-3-note-preview |
| `gemini-3.1-flash-lite.py` | Взаємодія з моделлю Gemini 3.1 Flash-Lite |
| `gemini-3.5-flash-lite.py` | Взаємодія з моделлю Gemini 3.5 Flash-Lite |
| `gemini-3.8-flash.py` | Взаємодія з моделлю Gemini 3.8 Flash |
| `gemma-4-31b-it.py` | Взаємодія з моделлю Gemma 4 31B IT |
| `.gitignore` | Перелік файлів і каталогів, виключених з Git |

Каталоги pages/ та fragments/ формуються під час виконання відповідних програмних модулів. У репозиторії наведено лише окремі приклади результатів попередньої обробки та сегментації.

### JSON-шаблони

Каталог `schemas/` містить:

- `birth_schema.json` — шаблон запису про народження;
- `marriage_schema.json` — шаблон запису про шлюб;
- `death_schema.json` — шаблон запису про смерть.

### Текстові інструкції

Каталог `prompts/` містить:

- `general_prompt.py` — загальні правила розпізнавання;
- `birth_prompt.py` — інструкція для записів про народження;
- `marriage_prompt.py` — інструкція для записів про шлюб;
- `death_prompt.py` — інструкція для записів про смерть.

---

## ▶️ Як запустити проєкт з нуля

### 1. Встановлення інструментів

Для запуску проєкту необхідно встановити:

- Python 3;
- pip;
- Git.

Для взаємодії з мультимодальними моделями необхідне підключення до Інтернету.
Дійсні API-ключі не публікуються в репозиторії проєкту.

### 2. Клонування репозиторію

```bash
git clone https://github.com/hrr7rr/course-work-FEI-24-Kovalska-M.git
cd course-work-FEI-24-Kovalska-M
```

### 3. Встановлення залежностей

```bash
python -m pip install pymupdf pillow opencv-python numpy requests
```

Або за допомогою файлу requirements.txt:

```bash
python -m pip install -r requirements.txt
```

### 4. Налаштування API

Для доступу до досліджуваних моделей необхідно отримати API-ключі:

- [Google AI Studio](https://aistudio.google.com/) - для моделей Gemini та Gemma;
- [Kilo](https://kilo.ai/) - для моделі dots-3-note-preview.

Отримані ключі необхідно вказати локально у відповідних програмних файлах взаємодії з моделями.


### 5. Попередня обробка документів

Вхідний PDF-файл метричної книги міститься в каталозі `input/`.

Для перетворення сторінок PDF-файлу на зображення необхідно виконати команду:

```bash
python main.py
```
Отримані зображення зберігатимуться в каталозі `pages/`.

### 6. Сегментація сторінок

Запустити програмний модуль сегментації.

```bash
python fragment_cropp.py
```

У каталозі `fragments/` будуть сформовані зображення окремих метричних записів із заголовками таблиць.

Для перевірки правильності сегментації також створюються зображення `check_boundaries.png` із позначеними межами записів.

### 7. Підготовка тестового набору

Відібрані зображення необхідно розмістити у відповідних підкаталогах:

```text
images_for_test/
├── birth/
├── marriage/
└── death/
```

Для відтворення проведеного дослідження можна використати вже підготовлений тестовий набір та пропустити етапи попередньої обробки і сегментації.

### 8. Запуск мультимодальних моделей

Послідовно запустити програмні файли, призначені для взаємодії з відповідними моделями.

```bash
python dots-3-note-preview.py
python gemini-3.1-flash-lite.py
python gemini-3.5-flash-lite.py
python gemini-3.8-flash.py
python gemma-4-31b-it.py
```

Усі команди необхідно виконувати з кореневого каталогу проєкту.

Результати опрацювання зображень зберігатимуться в каталозі `json_results/`.

Для кожної моделі формується файл `statistics.csv`, який містить інформацію про тривалість запитів, кількість спроб та статус опрацювання записів.

### 9. Оцінювання результатів

Після отримання відповідей моделей виконати команду:

```bash
python models_evaluation.py
```

Програма порівнює відповіді моделей з еталонними даними з каталогу `ground_truth/` та формує результати оцінювання.

За наявності раніше збережених відповідей моделей оцінювання можна виконати без повторних API-запитів.

---

## 🔌 Взаємодія з API

Проєкт використовує зовнішні API-сервіси Gemini API та Kilo Gateway API.

Запити містять зображення метричного запису та текстову інструкцію, сформовану на основі загального промпту, спеціалізованого промпту і відповідного JSON-шаблону.

Отримана текстова відповідь перетворюється на JSON-об'єкт та перевіряється на відповідність заданій структурі.

Основними компонентами JSON-відповіді є:

- `type` — тип метричного запису;
- `dates` — дати подій;
- `house_number` — номер будинку;
- `names` — інформація про осіб;
- `details` — додаткові характеристики;
- `transcription` — транскрипція оригінального тексту.

---

## 🖱️ Інструкція для користувача

Взаємодія з програмою здійснюється через командний рядок.

Користувач може виконати повний цикл опрацювання метричних книг або скористатися окремими етапами проєкту.

Для повторного оцінювання вже отриманих відповідей достатньо запустити модуль `models_evaluation.py`.

Результати оцінювання зберігаються в каталозі `evaluation_results/`:

- `summary.json` — узагальнені показники всіх моделей;
- `problems_part.json` — деталізовані результати та виявлені помилки;
- `models/` — окремі звіти для кожної моделі.

---

## 🧪 Проблеми і рішення

| Проблема | Рішення |
|---|---|
| Відсутні необхідні бібліотеки | Встановити залежності проєкту |
| API не приймає запит | Перевірити API-ключ та ідентифікатор моделі |
| Перевищено ліміт API-запитів | Продовжити тестування після відновлення ліміту |
| Перервано опрацювання записів | Повторно запустити відповідний програмний файл |
| Неправильно визначено межі записів | Перевірити зображення check_boundaries.png та скоригувати фрагменти |
| Не знайдено еталонних даних | Перевірити наявність файлів у ground_truth/ |
| Не знайдено результатів моделей | Перевірити вміст каталогу json_results/ |

---

## 🧾 Використані джерела

1. Мордвінцев В. М., Томазов В. В. [Метричні книги](https://resource.history.org.ua/cgi-bin/eiu/history.exe?&I21DBN=EIU&P21DBN=EIU&S21STN=1&S21REF=10&S21FMT=eiu_all&C21COM=S&S21CNR=20&S21P01=0&S21P02=0&S21P03=TRN=&S21COLORTERMS=0&S21STR=Metrychni_knygy). Енциклопедія історії України. Т. 6: Ла-Мі. Київ: Наукова думка, 2009.

2. AlKendi W. et al. [Advancements and Challenges in Handwritten Text Recognition: A Comprehensive Survey](https://www.mdpi.com/2313-433X/10/1/18). Journal of Imaging. 2024. Vol. 10, No. 1. Article 18. DOI: 10.3390/jimaging10010018.

3. Andrés J. et al. [The PARES Database: Information Extraction over Historical Parish Records](https://link.springer.com/article/10.1007/s10032-025-00531-z). International Journal on Document Analysis and Recognition (IJDAR). 2025. Vol. 28. P. 377–389. DOI: 10.1007/s10032-025-00531-z.

4. Secuodsoft Technologies Private Limited. [Що таке мультимодальний ШІ? Моделі, приклади та пояснення застосувань](https://ua.linkedin.com/pulse/what-multimodal-ai-models-examples-iwp7c?tl=uk). LinkedIn, 11.12.2025.

5. [Трансформер (Transformer)](https://prog.academy/ua/glossary/transformer). Prog Academy.

6. Mota Y. [Моделі мови зору: практичний посібник зі створення ШІ, який бачить](https://ua.linkedin.com/pulse/vision-language-models-practical-guide-building-ai-sees-n-ix-lo3kf?tl=uk). N-iX. LinkedIn, 14.07.2026.

7. Dots Studio. [dots3-note-prev - Model Card](https://huggingface.co/dots-studio/dots3-note-prev). Hugging Face.

8. Google DeepMind. [Gemini 3.1 Flash-Lite - Model Card](https://deepmind.google/models/model-cards/gemini-3-1-flash-lite).

9. Google DeepMind. [Gemini 3.5 Flash-Lite - Model Card](https://deepmind.google/models/model-cards/gemini-3-5-flash-lite/).

10. Google DeepMind. [Gemini 3.8 Flash - Model Card](https://deepmind.google/models/model-cards/gemini-3-8-flash/).

11. Google. [gemma-4-31B-it - Model Card](https://huggingface.co/google/gemma-4-31B-it). Hugging Face.

12. [Метричні книги сіл Накваша, Тетильківці, повіт Броди, за 1847–1855 рр.](https://archium.tsdial.archives.gov.ua/file-viewer/141313). Центральний державний історичний архів України, м. Львів (ЦДІАЛ України). Ф. 201. Оп. 4а. Спр. 4036. 69 арк.

13. [Images](https://pymupdf.readthedocs.io/en/latest/recipes-images.html). PyMuPDF documentation.

14. [Image module](https://pillow.readthedocs.io/en/stable/reference/Image.html). Pillow documentation.

15. [Image Thresholding](https://docs.opencv.org/4.13.0/d7/d4d/tutorial_py_thresholding.html). OpenCV 4.13.0 documentation.

16. Tsesmelis T. [Extract horizontal and vertical lines by using morphological operations](https://docs.opencv.org/4.12.0/dd/dd7/tutorial_morph_lines_detection.html). OpenCV 4.12.0 documentation.

17. Yadav A. [OpenCV Line Detection](https://medium.com/@amit25173/opencv-line-detection-ccf6ee026c5c). Medium, 14.08.2024.

18. BestCodes. [Levenshtein Distance: A Powerful Algorithm for String Comparison](https://dev.to/best_codes/understanding-levenshtein-distance-a-powerful-algorithm-for-string-comparison-4p4a). DEV Community, 21.12.2023.

19. Kashyap P. [Understanding Precision, Recall, and F1 Score Metrics](https://medium.com/@piyushkashyap045/understanding-precision-recall-and-f1-score-metrics-ea219b908093). Medium, 02.12.2024.

20. [Hungarian Algorithm for Assignment Problem (Introduction and Implementation)](https://www.geeksforgeeks.org/dsa/hungarian-algorithm-assignment-problem-set-1-introduction/). GeeksforGeeks, 26.04.2025.

21. [Rate limits](https://aistudio.google.com/u/0/rate-limit). Google AI Studio.

22. [Dots Studio: Dots3-Note Preview (free) Coding Benchmark](https://kilo.ai/docs/gateway/usage-and-billing#rate-limiting). Kilo Code.

---

## 📷 Приклади роботи програми

### Початкова сторінка метричної книги

![Початкова сторінка](image.png)

### Результат визначення меж метричних записів

![Визначення меж](fragments/page_62_right/check_boundaries.png)

### Результат сегментації окремого запису

![Метричний запис](images_for_test/birth/fragment_004_52_left.png)

