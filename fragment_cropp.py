from pathlib import Path
import re
import cv2
import numpy as np

INPUT = Path('pages')
OUTPUT = Path('fragments')
SMALL_HEIGHT = 1200


SIDE_MARGIN = 0.05  # Додавання по 5% ширини сторінки ліворуч і праворуч
ROW_MARGIN = 0.07  # Додавання по 7% висоти запису зверху та знизу
cv2.setNumThreads(1)


def get_ink(image): # чорний текст і лінії стають білими на чорному фоні
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY_INV, 31, 10)


def remove_grid(ink, vertical_size, horizontal_size): # прибираємо довгі лінії таблиці, щоб залишився переважно почерк
    vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, vertical_size))
    vertical_lines = cv2.morphologyEx(ink, cv2.MORPH_OPEN, vertical_kernel)
    text = cv2.subtract(ink, cv2.dilate(vertical_lines, np.ones((3, 3), np.uint8)))
    horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (horizontal_size, 1))
    horizontal_lines = cv2.morphologyEx(text, cv2.MORPH_OPEN, horizontal_kernel)
    return cv2.subtract(text, horizontal_lines)


def paper_bounds(image): # знаходимо краї світлого паперу, сама таблиця залишається цілою
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (7, 7), 0)
    _, white = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    size = max(9, min(h, w) // 60)
    white = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((size, size), np.uint8))
    contours, _ = cv2.findContours(white, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0, 0, w, h

    biggest = contours[0]
    for contour in contours:
        if cv2.contourArea(contour) > cv2.contourArea(biggest):
            biggest = contour
    x, y, width, height = cv2.boundingRect(biggest)
    area = cv2.contourArea(biggest) / (h * w)
    if area < 0.12 or width < w * 0.22 or height < h * 0.40:
        return 0, 0, w, h

    pad = max(3, round(min(h, w) * 0.007))
    return max(0, x - pad), max(0, y - pad), min(w, x + width + pad), min(h, y + height + pad)


def get_vertical_lines(image): # пошук довгих вертикальних ліній колонок
    ink = get_ink(image)
    h, w = ink.shape
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(20, h // 13)))
    lines = cv2.morphologyEx(ink, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(lines, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    found = []
    for contour in contours:
        x, y, width, height = cv2.boundingRect(contour)
        if height > h * 0.38 and width < max(14, w * 0.03):
            found.append((x + width // 2, y, y + height, height))
    found.sort()

    columns = []
    for line in found:
        if not columns or line[0] - columns[-1][0] > max(4, w // 90):
            columns.append(line)
    return columns


def get_horizontal_segments(image): # пошук коротких і довгих горизонтальних штрихів
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    detector = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
    found = detector.detect(gray)[0]
    segments = []
    if found is None:
        return segments

    for x1, y1, x2, y2 in found.reshape(-1, 4):
        dx = x2 - x1
        dy = y2 - y1
        if abs(dx) < 20:
            continue
        slope = dy / dx
        if abs(slope) < 0.10:
            segments.append((float(x1), float(y1), float(x2), float(y2),
                             abs(float(dx)), float(slope)))
    return segments


def find_header(image, vertical, segments): # пошук верху та низу надрукованої шапки
    h, w = image.shape[:2]
    if len(vertical) >= 3:
        xs = [line[0] for line in vertical]
        left = int(np.percentile(xs, 5))
        right = int(np.percentile(xs, 95))
    else:
        left, right = 0, w
    if right - left < w * 0.35:
        left, right = 0, w

    width = right - left
    step = max(3, round(h * 0.006))
    lines = []
    for y in range(2, round(h * 0.34), step):
        filled = np.zeros(width, dtype=np.uint8)
        for x1, y1, x2, y2, length, slope in segments:
            if abs((y1 + y2) / 2 - y) > step or abs(slope) > 0.055:
                continue
            a = max(left, round(min(x1, x2)))
            b = min(right, round(max(x1, x2)))
            if b - a >= max(9, round(w * 0.024)):
                filled[a - left:b - left] = 1
        coverage = float(np.mean(filled))
        if coverage >= 0.60:
            lines.append((y, coverage))

    # Якщо одна лінія займає кілька сусідніх пікселів, то залишаємо одну
    strong = []
    for y, coverage in lines:
        if strong and y - strong[-1][0] <= step * 2:
            if coverage > strong[-1][1]:
                strong[-1] = (y, coverage)
        else:
            strong.append((y, coverage))
    if len(strong) < 2:
        return None, None

    # шапки може взагалі не бути
    if len(vertical) >= 6:
        starts_at_top = 0
        for x, top, bottom, length in vertical:
            if top < h * 0.025:
                starts_at_top += 1
        if starts_at_top >= len(vertical) * 0.60 and strong[0][0] > h * 0.025:
            return None, None

    # вибір лише тих рамок, між якими є риски для підзаголовків
    pairs = []
    for first_y, coverage in strong:
        if first_y > h * 0.20:
            break
        for last_y, coverage in strong:
            distance = last_y - first_y
            if not h * 0.055 <= distance <= h * 0.175:
                continue
            has_middle = False
            for x1, y1, x2, y2, length, slope in segments:
                middle_y = (y1 + y2) / 2
                if first_y + 5 < middle_y < last_y - 5:
                    if length > w * 0.07 and abs(slope) < 0.07:
                        has_middle = True
                        break
            if has_middle:
                pairs.append((first_y, last_y))
                break
    if not pairs:
        return None, None

    candidates = []
    for first_y, last_y in pairs:
        starts = 0
        for x, line_top, line_bottom, length in vertical:
            if abs(line_top - first_y) < max(9, h * 0.018):
                starts += 1
        candidates.append((first_y, last_y, starts))

    good = [item for item in candidates if item[2] >= 2]
    if good:
        top, bottom = good[0][:2]
    else:
        top, bottom = candidates[0][:2]
        if top < h * 0.02 and len(candidates) >= 2:
            first_coverage = 0
            for y, coverage in strong:
                if y == top:
                    first_coverage = coverage
            next_top, next_bottom = candidates[1][:2]
            if first_coverage < 0.92 and next_top - top < h * 0.065:
                top, bottom = next_top, next_bottom

    # перевірка, щоб не переплутати край паперу з шапкою
    sure_pairs = []
    other_pairs = []
    for first_y, last_y, starts in candidates:
        distance = last_y - first_y
        if first_y < h * 0.025 or first_y > h * 0.15:
            continue
        if distance < h * 0.085 or distance > h * 0.165:
            continue
        exact_starts = 0
        for x, line_top, line_bottom, length in vertical:
            if abs(line_top - first_y) < max(5, h * 0.008):
                exact_starts += 1
        other_pairs.append((first_y, last_y))
        if exact_starts >= 2:
            sure_pairs.append((first_y, last_y))

    if sure_pairs:
        sure_pairs.sort()
        top, bottom = sure_pairs[0]
    elif other_pairs and (top < h * 0.025 or bottom - top < h * 0.085 or top > h * 0.15):
        other_pairs.sort()
        top, bottom = other_pairs[0]
    return max(0, top - 2), min(h - 1, bottom + 2)


def line_votes(segments, h, left, right, first, last, minimum_length): # кожен відрізок додає бали до можливої межі рядка
    width = right - left
    middle = (left + right) / 2
    votes = np.zeros(h, dtype=float)
    for x1, y1, x2, y2, length, slope in segments:
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        if not first < center_y < last:
            continue
        if not left - 10 <= center_x <= right + 10:
            continue
        if length < minimum_length:
            continue
        level = round(y1 + slope * (middle - x1))
        if not first < level < last:
            continue
        weight = min(length, width * 0.28) / width
        for yy in range(max(0, level - 3), min(h, level + 4)):
            votes[yy] += weight
    return votes


def find_rows_from_lines(image, vertical, segments, header_bottom): # пошук межі рядків за відрізками ліній таблиці
    h, w = image.shape[:2]
    if len(vertical) >= 3:
        left, right = vertical[0][0], vertical[-1][0]
    else:
        left, right = 0, w - 1
    width = right - left
    if width < w * 0.35:
        return []

    if header_bottom is None:
        first = round(h * 0.08)
    else:
        first = header_bottom + max(12, round(h * 0.04))
    last = round(h * 0.95)
    votes = line_votes(segments, h, left, right, first, last,
                       max(25, width * 0.064))

    possible = []
    for y in range(first + 1, last - 1):
        if votes[y] > 0.12 and votes[y] >= votes[y - 1] and votes[y] > votes[y + 1]:
            possible.append(y)

    # Спочатку беруться найчіткіші межі, дуже близькі не дублюють
    chosen = []
    gap = max(20, round(h * 0.025))
    remaining = possible.copy()
    while remaining:
        y = remaining[0]
        for number in remaining:
            if votes[number] > votes[y]:
                y = number
        remaining.remove(y)
        too_close = False
        for old in chosen:
            if abs(y - old) < gap:
                too_close = True
                break
        if not too_close:
            chosen.append(y)
    chosen.sort()

    if len(chosen) < 2 or header_bottom is None:
        return chosen
    distances = [chosen[i + 1] - chosen[i] for i in range(len(chosen) - 1)]
    usual = float(np.median(distances))
    if usual <= h * 0.08:
        return chosen

    # пошук слабших меж лише у великих проміжках
    weak_votes = line_votes(segments, h, left, right, first, last,
                            max(18, width * 0.03))
    weak_lines = []
    for y in range(first + 1, last - 1):
        if weak_votes[y] >= 0.05 and weak_votes[y] >= weak_votes[y - 1]:
            if weak_votes[y] > weak_votes[y + 1]:
                if not weak_lines or y - weak_lines[-1] >= 18:
                    weak_lines.append(y)

    borders = [header_bottom] + chosen + [last]
    extra = []
    for i in range(len(borders) - 1):
        a, b = borders[i], borders[i + 1]
        if b - a <= max(1.65 * usual, h * 0.095):
            continue
        current = a
        for attempt in range(4):
            if b - current <= max(1.65 * usual, h * 0.095):
                break
            candidates = []
            for y in weak_lines:
                if current + max(20, usual * 0.45) < y < b - max(20, usual * 0.45):
                    candidates.append(y)
            if not candidates:
                break
            target = current + usual
            candidate = candidates[0]
            for number in candidates:
                if abs(number - target) < abs(candidate - target):
                    candidate = number
            if abs(candidate - target) > usual * 0.42:
                break
            extra.append(candidate)
            current = candidate

    chosen.extend(extra)
    chosen.sort()
    return chosen


def find_rows(image, vertical, segments, header_bottom): # додатковий пошук пропущених меж за текстом і частинами ліній
    rows = find_rows_from_lines(image, vertical, segments, header_bottom)
    h, w = image.shape[:2]
    if len(rows) < 3 or len(vertical) < 3:
        return rows
    left, right = vertical[0][0], vertical[-1][0]
    width = right - left
    if width < w * 0.4:
        return rows

    slopes = []
    for x1, y1, x2, y2, length, slope in segments:
        y = (y1 + y2) / 2
        if length >= w * 0.045 and abs(slope) < 0.08 and y > (header_bottom or 0) + 12:
            slopes.append(slope)
    if not slopes:
        return rows
    page_slope = float(np.median(slopes))
    center_x = (left + right) / 2

    # Прибираємо сітку, щоб перевіряти тільки рукопис
    text = remove_grid(get_ink(image), max(18, h // 15), max(20, w // 12))
    date_columns = []
    name_column = None
    for i in range(len(vertical) - 1):
        a = vertical[i][0] + 3
        b = vertical[i + 1][0] - 3
        col_width = b - a
        if a > left + width * 0.55:
            continue
        if width * 0.04 < col_width < width * 0.24:
            date_columns.append((a, b))
        if name_column is None and width * 0.15 < col_width < width * 0.40:
            name_column = (a, b)
    if name_column is None:
        return rows

    first = (header_bottom or 0) + max(12, round(h * 0.025))
    last = round(h * 0.95)
    levels = []
    for x1, y1, x2, y2, length, slope in segments:
        x = (x1 + x2) / 2
        y = (y1 + y2) / 2
        if length < max(16, w * 0.028) or abs(slope) > 0.085:
            continue
        if x < left or x > right or y < first or y > last:
            continue
        common_y = round(y + page_slope * (center_x - x))
        levels.append((common_y, x, length))
    levels.sort()

    groups = []
    tolerance = max(5, round(h * 0.007))
    for y, x, length in levels:
        if not groups or y - groups[-1][-1][0] > tolerance:
            groups.append([])
        groups[-1].append((y, x, length))
    if not groups:
        return rows

    distances = [rows[i + 1] - rows[i] for i in range(len(rows) - 1)]
    typical = float(np.median(distances))
    gap = max(18, round(h * 0.028))
    added = []
    borders = [(header_bottom or 0)] + rows + [last]
    for i in range(len(borders) - 1):
        start, finish = borders[i], borders[i + 1]
        if finish - start < max(typical * 1.65, h * 0.075):
            continue
        for group in groups:
            y = round(float(np.median([line[0] for line in group])))
            if y - start < gap or finish - y < gap:
                continue
            too_close = False
            for old in rows + added:
                if abs(y - old) < gap:
                    too_close = True
                    break
            if too_close:
                continue

            total = 0
            zones = set()
            xs = []
            for level, x, length in group:
                total += length
                xs.append(x)
                zone = int((x - left) * 8 / width)
                zones.add(max(0, min(7, zone)))
            if len(zones) < 3 or total < width * 0.20:
                continue
            if max(xs) - min(xs) < width * 0.42:
                continue

            # Не розрізаємо крізь щільний текст імені
            a, b = name_column
            middle_x = (a + b) / 2
            local_y = round(y - page_slope * (center_x - middle_x))
            band = max(3, round(h * 0.006))
            name_text = text[:, a:b]
            at_line = np.mean(name_text[max(0, local_y - band):min(h, local_y + band)] > 0)
            before = np.mean(name_text[max(0, local_y - 20):max(1, local_y - 8)] > 0)
            after = np.mean(name_text[min(h, local_y + 8):min(h, local_y + 20)] > 0)
            around = (before + after) / 2
            if at_line > 0.14 or at_line > around * 0.90 + 0.04:
                continue

            date_has_text = False
            for da, db in date_columns[:4]:
                middle_x = (da + db) / 2
                local_y = round(y - page_slope * (center_x - middle_x))
                part = text[max(0, local_y - 35):min(h, local_y + 35), da:db]
                if part.size and np.mean(part > 0) > 0.025:
                    date_has_text = True
                    break
            if date_columns and not date_has_text:
                continue
            added.append(y)

    result = rows + added
    result.sort()
    return result


def find_gaps_after_notes(image, existing_rows, header_bottom, vertical): # пошук можливого нового запису під поперечним рукописним написом
    h, w = image.shape[:2]
    if len(existing_rows) < 2:
        return []
    if len(vertical) >= 3 and vertical[-1][0] - vertical[0][0] > w * 0.55:
        left, right = max(0, vertical[0][0]), min(w, vertical[-1][0])
    else:
        left, right = round(w * 0.03), round(w * 0.96)
    width = right - left
    if width < w * 0.45:
        return []

    ink = remove_grid(get_ink(image), max(20, h // 15), max(24, width // 9))
    date1 = left + round(width * 0.03)
    date2 = left + round(width * 0.21)
    name1 = left + round(width * 0.22)
    name2 = left + round(width * 0.58)
    if name2 <= name1 or date2 <= date1:
        return []

    dates = np.mean(ink[:, date1:date2] > 0, axis=1)
    names = np.mean(ink[:, name1:name2] > 0, axis=1)
    all_text = np.mean(ink[:, left:right] > 0, axis=1)
    distances = [existing_rows[i + 1] - existing_rows[i] for i in range(len(existing_rows) - 1)]
    usual = float(np.median(distances))
    if usual < h * 0.035:
        return []

    borders = [header_bottom if header_bottom is not None else 0] + existing_rows + [round(h * 0.95)]
    result = []
    safe_gap = max(12, round(h * 0.022))
    text_range = max(12, round(h * 0.023))
    for i in range(len(borders) - 1):
        a, b = borders[i], borders[i + 1]
        if b - a < max(usual * 1.75, h * 0.10):
            continue
        best_y = None
        best_score = -1
        for y in range(a + safe_gap, b - safe_gap):
            above1 = max(a, y - text_range * 2)
            above2 = max(a, y - 4)
            below1 = min(b, y + 4)
            below2 = min(b, y + text_range * 2)
            if above2 <= above1 or below2 <= below1:
                continue
            date_below = float(np.mean(dates[below1:below2]))
            name_below = float(np.mean(names[below1:below2]))
            ink_above = float(np.mean(all_text[above1:above2]))
            ink_at = float(np.mean(all_text[max(0, y - 2):min(h, y + 3)]))
            if date_below < 0.025 or name_below < 0.028 or ink_above < 0.025:
                continue
            active = 0
            for zone in range(8):
                x1 = left + round(width * zone / 8)
                x2 = left + round(width * (zone + 1) / 8)
                part = ink[above1:above2, x1:x2]
                if part.size and np.mean(part > 0) > 0.03:
                    active += 1
            if active < 5:
                continue
            around = (ink_above + date_below + name_below) / 3
            if ink_at > around * 0.78:
                continue
            score = around - ink_at + active * 0.004
            if score > best_score:
                best_score, best_y = score, y
        if best_y is not None:
            result.append(best_y)
    return result


def crop_bigger(original, page, y1, y2, extra_top=0, extra_bottom=0): # вирізається трошки більша область, не міняючи знайдені координати
    big = page['big']
    paper_x = page['paper_x']
    paper_y = page['paper_y']

    margin_x = round(big.shape[1] * SIDE_MARGIN)

    left = max(0, paper_x - margin_x)
    right = min(original.shape[1], paper_x + big.shape[1] + margin_x)
    top = max(0, paper_y + y1 - extra_top)
    bottom = min(original.shape[0], paper_y + y2 + extra_bottom)

    return original[top:bottom, left:right].copy()


def sort_by_number(path):
    parts = re.split(r'(\d+)', path.stem)
    result = []
    for part in parts:
        if part.isdigit():
            result.append(int(part))
        else:
            result.append(part.lower())
    return result


def main():
    if not INPUT.is_dir():
        print('Не знайдена папка pages.')
        return
    OUTPUT.mkdir(exist_ok=True)
    paths = []
    for path in INPUT.iterdir():
        if path.suffix.lower() in ('.png', '.jpg', '.jpeg', '.tif', '.tiff'):
            paths.append(path)
    paths.sort(key=sort_by_number)

    # Якщо в папці є розділені left/right, цілий розворот пропускається
    split = set()
    for path in paths:
        if path.stem.endswith('_left') or path.stem.endswith('_right'):
            split.add(path.stem.rsplit('_', 1)[0])
    paths = [path for path in paths if path.stem not in split]

    pages = []
    for path in paths:
        original = cv2.imread(str(path))
        if original is None:
            print('Помилка відкриття:', path.name)
            continue
        scale = min(1.0, SMALL_HEIGHT / original.shape[0])
        if scale < 1:
            small = cv2.resize(original, None, fx=scale, fy=scale,
                               interpolation=cv2.INTER_LINEAR)
        else:
            small = original.copy()
        x1, y1, x2, y2 = paper_bounds(small)
        small = small[y1:y2, x1:x2].copy()
        big = original[round(y1 / scale):round(y2 / scale),
                       round(x1 / scale):round(x2 / scale)].copy()
        if min(small.shape[:2]) < 100:
            continue
        vertical = get_vertical_lines(small)
        segments = get_horizontal_segments(small)
        header_top, header_bottom = find_header(small, vertical, segments)
        pages.append({'path': path, 'small': small, 'big': big,
                      'vertical': vertical, 'segments': segments,
                      'header_top': header_top, 'header_bottom': header_bottom,
                      'paper_x': round(x1 / scale), 'paper_y': round(y1 / scale)})
        print('Аналіз:', path.name, 'шапка:', header_top, header_bottom)

    for page in pages:

        original = cv2.imread(str(page['path']))
        small, big = page['small'], page['big']
        h, w = small.shape[:2]
        factor = big.shape[0] / h
        folder = OUTPUT / page['path'].stem
        folder.mkdir(parents=True, exist_ok=True)

        top, bottom = page['header_top'], page['header_bottom']
        if bottom is not None:
            header = crop_bigger(
                original, page,
                round(top * factor),
                round((bottom + 2) * factor)
            )
        else:
            print('Не вдалося визначити заголовок:', page['path'].name)
            continue

        old_rows = find_rows_from_lines(small, page['vertical'], page['segments'], bottom)
        rows = find_rows(small, page['vertical'], page['segments'], bottom)
        note_rows = find_gaps_after_notes(small, rows, bottom, page['vertical'])
        for y in note_rows:
            far = True
            for old in rows:
                if abs(y - old) <= max(14, h // 40):
                    far = False
                    break
            if far:
                rows.append(y)
        rows.sort()
        new_rows = [y for y in rows if y not in old_rows]

        check = small.copy()
        if top is not None:
            cv2.line(check, (0, top), (w - 1, top), (0, 255, 255), 2)
            cv2.line(check, (0, bottom), (w - 1, bottom), (255, 0, 0), 2)
        for y in old_rows:
            cv2.line(check, (0, y), (w - 1, y), (0, 0, 255), 2)
        for y in new_rows:
            cv2.line(check, (0, y), (w - 1, y), (0, 200, 0), 2)
        cv2.imwrite(str(folder / 'check_boundaries.png'), check)

        start = bottom if bottom is not None else 0
        boundaries = [start] + rows + [h]
        count = 0
        for i in range(len(boundaries) - 1):
            y1 = round(boundaries[i] * factor)
            y2 = round(boundaries[i + 1] * factor)
            if y2 - y1 < max(10, round(big.shape[0] * 0.018)):
                continue

            extra = round((y2 - y1) * ROW_MARGIN)
            top_extra = extra
            if i == 0 and bottom is not None:
                top_extra = 0
            row = crop_bigger(original, page, y1, y2, top_extra, extra)
            if row.size == 0:
                continue
            count += 1
            if header is not None:
                cv2.imwrite(str(folder / f'fragment_{count:03d}.png'), np.vstack((header, row)))

if __name__ == '__main__':
    main()