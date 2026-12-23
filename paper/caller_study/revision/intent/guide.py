"""Produce local author instructions and exact, journal-specific file manifests.

This module reads existing analyses only. It never submits or transfers files.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from hashlib import sha256
from io import StringIO
from statistics import mean
import json
import os
from pathlib import Path
from zipfile import ZipFile

from .manuscript import OUTPUT, STAT, HERE, Study, one, rows, num
from .stats import check

JOURNALS = ("PLOS_ONE", "Vector")
REGISTRY = "https://doi.org/10.17605/OSF.IO/XQ6EU"
REVIEW = "Independent/recount.zip"
REVIEW_DIGEST = "387b9bfaa45d0126113c12e787d46e3db3030fdbb60faf16d40e2c12bdc73f77"
# IDs match captions in the corresponding editable manuscript.
SPLIT = {2, 3, 10, 11, 12}
LOCATIONS = {1: "..", 2: "../Combined", 3: "../Combined", 4: "../Combined",
             5: "../Extended", 6: "../Expanded", 7: ".", 8: ".", 9: "."}
MODES = {"main": ("Основное сравнение", 6228), "table": ("Без текста кода", 6228),
         "repeat": ("Повтор без изменений", 1212), "value": ("Ответ True или False", 462),
         "reason": ("Olmo 3 Think", 404)}


def file_digest(path):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size > 0, str(path))
    h = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(262144), b""):
            h.update(chunk)
    return h.hexdigest()


def journal_files(journal):
    check(journal in JOURNALS, "journal")
    plos = journal == JOURNALS[0]
    d = OUTPUT / journal
    yield "Manuscript", d / ("Manuscript.docx" if plos else "Manuscript_Vector.docx")
    yield "Cover letter", d / "Cover_letter.docx"
    for n in range(1, 5):
        yield f"Figure {n}", OUTPUT / f"figures/Fig{n}.tif"
    if not plos:
        yield "Corresponding author profile (complete privately)", d / "Corresponding_author_profile.docx"
        yield "Supplementary material for review (TOC)", d / "Graphical_entry.docx"
        yield "TOC image source if requested", d / "Graphical_abstract.tif"
    for n in range(1, 13 if plos else 10):
        base = d / "Supporting" if plos and n in SPLIT else OUTPUT / LOCATIONS[n]
        yield f"S{n} File", base / f"S{n}_File.{'pdf' if n == 7 else 'zip'}"


def manifest(journal, digests):
    out = StringIO(newline="")
    w = csv.writer(out, lineterminator="\n")
    w.writerow(("journal", "role", "filename", "path_from_manifest", "bytes", "sha256"))
    seen = set()
    for role, path in journal_files(journal):
        path = path.resolve()
        check(path.is_relative_to(OUTPUT.parent) and path.name not in seen, "duplicate or external file")
        check("Independent" not in path.parts and path.name != "Study.pdf", "review copy only")
        seen.add(path.name)
        size = path.stat().st_size
        if journal == "PLOS_ONE":
            check(size < (10_000_000 if path.suffix == ".tif" else 20_000_000), path.name)
        if path not in digests:
            digests[path] = file_digest(path)
        w.writerow((journal, role, path.name, os.path.relpath(path, OUTPUT / journal), size, digests[path]))
    check(len(seen) == 18, "slot count")
    return out.getvalue()


def fmt(n):
    return f"{int(n):,}".replace(",", " ")


def comma(x):
    return num(x).replace(".", ",")


def counts():
    res = []
    for mode, (label, expected) in MODES.items():
        path = STAT / "Prospective" / f"{mode}_ledger.csv"
        states = Counter()
        if path.exists():
            with path.open(encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    state = r["state"]
                    check(state in ("valid", "invalid", "error", "no_terminal", "unlaunched"),
                          "unknown ledger state")
                    check((state in ("valid", "invalid", "error")) == bool(r["terminal"]), "finished")
                    states[state] += 1
            check(states.total() == expected, f"wrong size {mode}")
        ok, bad = states["valid"], states["invalid"]
        res.append((label, expected, ok + bad, ok, bad, expected - ok - bad))
    return res


def extra_reading(root):
    detail = rows(root,"format_checks")
    repeats = one(rows(root,"repeat_overview"),profile="panel",arm="posterior",axis="row")
    source = one(rows(root,"source_overview"),profile="panel")
    original = sum(int(repeats[k]) for k in ("same_direction","opposite","original_only"))
    has_reason = any(r["mode"] == "reason" for r in detail)
    demo = ("Кнопка **Open all five schedules on natsort** покажет все пять режимов на одном примере. " if has_reason else
            "В локальных файлах пока нет результатов Olmo 3 Think. Серию отправили на Kaggle, но доступ прервался до получения файла. Нулевое число полученных записей в этой строке ничего не говорит о качестве ответов или о ходе задания на сервере. ")
    out = ["## Что менялось между запусками",
           "",
           "| Сравнение | Файл изменился | Исходно | В сравнении |",
           "|---|---:|---:|---:|"]
    for mode in ("repeat","table","value","reason"):
        group = [r for r in detail if r["mode"]==mode]
        if not group:
            continue
        rates = [r for r in group if r["arm"]=="stated"]
        def estimate(k):
            if len(rates)!=(1 if mode=="reason" else 3) or any(not r.get(k) for r in rates):
                return "—"
            return comma(mean(float(r[k]) for r in rates))+"%"
        move = sum(int(r["changed"]) for r in group)
        n = sum(int(r["valid"]) for r in group)
        out.append(f"| {MODES[mode][0]} | {fmt(move)} из {fmt(n)} | {estimate('base_pct')} | {estimate('alt_pct')} |")
    out.extend(["",
        "Второй столбец показывает, как часто два допустимых ответа указывали на разные файлы. В него входят и контрольные задания, если они были. Последние два столбца показывают среднюю потерю на заданиях с указанной надёжностью и без готовых вероятностей. Для каждой строки исходный набор свой. При допустимом ответе потеря равна ожидаемой доле несовпадений, при неверном формате она равна единице."])
    if has_reason:
        reason = [r for r in detail if r["mode"]=="reason"]
        answered = [r for r in reason if r["arm"] in ("hidden","stated","posterior")]
        invalid = sum(int(r["invalid"]) for r in reason)
        limits = sum(int(r["length_invalid"]) for r in reason)
        controls = sum(int(r["valid"]) for r in reason if r["arm"] in ("copy","named"))
        decisions = sum(int(r["valid"]) for r in answered)
        total = sum(int(r["n"]) for r in answered)
        check((invalid, limits, controls, decisions, total)==(394,374,9,1,308),"Think interpretation")
        out.extend(["",f"**Почему у Olmo 3 Think стоит 100%.** В {invalid} случаях итоговое поле было пустым. В {limits} из них сервис сообщил о достижении лимита в 768 токенов, в {invalid-limits} — об обычной остановке. Из десяти ответов A или B девять пришлись на контрольные вопросы. Из {total} заданий выбора модель ответила только на одно, с двумя готовыми вероятностями. На всех 88 заданиях с одной указанной надёжностью итоговое поле было пустым. Поэтому 100% в строке Think отражают штраф за отсутствие выбора. О качестве выбранных файлов по этой серии судить нельзя."])
    out.extend(["",
        f"На шести библиотеках перестановка вероятностей в основном запуске изменила выбор в {fmt(original)} из {fmt(repeats['valid'])} сравнимых пар. "
        f"При повторе в том же направлении изменился выбор в {fmt(repeats['same_direction'])} парах, в обратном — в {fmt(repeats['opposite'])}. "
        f"Когда мы повторили оба запроса каждой пары без изменения порядка строк, выбор изменился в {fmt(repeats['fixed_prompt_changes'])} из {fmt(2*int(repeats['valid']))} сравнений.",
        "",
        f"Убрали код и сохранили таблицу примеров. В {fmt(source['same'])} парах перестановка строк с вероятностями снова изменила выбор в ту же сторону, "
        f"в {fmt(source['opposite'])} парах — в обратную. В {fmt(source['with_only'])} парах выбор менялся только при наличии кода, "
        f"ещё в {fmt(source['without_only'])} — только без него. [Данные по трём моделям](Statistics/Diagnostics/source_overview.csv).",
        "",
        "Откройте **Compare matched runs** в [демонстрации](Explorer.html). "+demo+"[Сводная таблица](Statistics/Diagnostics/format_checks.csv) разделяет ответы с ошибками формата, остановки по числу токенов и отсутствующие результаты."])
    return "\n".join(out)


def readme():
    st = Study()
    check(st.complete and st.replies == 6228 and st.primary["decision"] == "negative", "unreviewed primary result")
    row = one(st.transitions, arm="posterior", profile="panel", scope="all", axis="row")
    check((row["switched"], row["valid"], row["masked"]) == ("271", "1368", "191"), "paired counts")
    data = counts()
    totals = [sum(x[i] for x in data) for i in range(1, 6)]
    lines = ["| Серия | План | Записей | Допустимые ответы | Ошибки формата | Нет в архиве |",
             "|---|---:|---:|---:|---:|---:|"]
    for name, *ns in [*data, ("**Всего**", *totals)]:
        lines.append("| " + " | ".join([name, *[fmt(v) for v in ns]]) + " |")
    repo = STAT / "Repositories"
    tm = json.loads((repo / "timeline.json").read_bytes())
    groups = rows(repo, "continuation")
    main = one(groups, scope="all_E", condition="original")
    later = one(groups, scope="later_E", condition="original")
    n = sum(int(one(groups, scope=k, condition="original")["scans"])
            for k in ("topic_R", "all_E", "operation_T"))
    recheck = rows(repo, "audit_commits")
    same = sum(r["identical"] == "1" for r in recheck)
    body_checks = rows(st.d, "httpx_public_summary")
    bodies = one(body_checks, scope="all", panel="A")
    requests = one(body_checks, scope="all", panel="B")
    strict = one(rows(st.d, "httpx_public_pairs"), unshared=1, nonempty=1)
    plan = tm["attempted"]
    table = "\n".join(lines)
    return f"""# Как прочитать и проверить статью

**Версия для авторов от 22 декабря 2026 года.** [Статья с рисунками](Study.pdf) · [Техническое приложение](S7_File.pdf) · [Демонстрация](Explorer.html) · [План на OSF]({REGISTRY}) · [Что осталось авторам](../../revision/intent/AUTHOR_CHECKS_RU.md)

## Что получилось

Мы проверили, как три конфигурации моделей выбирают между двумя файлами Python. В каждом из 30 проектов файлы отличались одной настройкой. Мы задали оба возможных запроса и для каждого сравнили результат на восьми скрытых входах. Это позволяет измерить последствия выбора, даже когда неизвестно, чего хочет конкретный человек.

**Основная гипотеза не подтвердилась.** Когда моделям сообщили, как часто пример отражал запрос, ожидаемая доля несовпадений выросла с 34,17% до 34,92%. Рост составил 0,75 процентного пункта, 95%-й интервал при повторном отборе проектов от 0,19 до 1,31. Простое правило выбора более вероятной настройки дало 9,33%. Когда обе вероятности предъявили уже посчитанными, показатель моделей снизился до 30,89%. Это отдельное сравнение.

В 271 из 1 368 пар перестановка двух строк с вероятностями изменила выбранный файл. В 191 из этих случаев оба варианта прошли одну и ту же проверку и разошлись на других входах. В [демонстрации](Explorer.html) нажмите **Swap probability rows**. В примере с TOML одна версия теряет символ возврата каретки, хотя обе проходят проверку на короткой строке. Мы наблюдали это поведение у специально составленных клиентов. Частота сбоев в работающих системах неизвестна.

**Проверка на других строках.** Взяли из [открытых тестов TOML](../../revision/intent/TOML_FIXTURES.md) все строковые значения и исключили те, что уже входили в опыт. Из 236 разных строк в 25 изменился записанный текст документа. После чтения один вариант сохранил все исходные строки, другой заменил CRLF на LF в трёх. Два разных парсера дали одинаковые результаты. Из 48 пар решений на этой библиотеке перестановка вероятностей в девяти парах вела к потере символа на этих трёх входах, в одной восстанавливала его. Это дополнительная проверка на сохранённых решениях. [Замеры](Statistics/Diagnostics/toml_summary.csv) и [переходы](Statistics/Diagnostics/toml_effects.csv) приведены отдельно.

**Что пропустил один тест.** При показанной надёжности примера 42,07% прошедших проверку решений дали хотя бы одно несовпадение на восьми скрытых входах. Если считать отдельные вызовы прошедших проверку файлов, доля отличающихся результатов составила 27,20%. В сумме на эти файлы пришлось 66,03% всех ожидаемых несовпадений. Последние два показателя получены в [дополнительном анализе](Statistics/Diagnostics/passing.csv) после просмотра результатов. Для другого набора тестов доли будут другими.

**Что показала проверка из Kombu.** [Одна проверка из тестов проекта](../../revision/intent/KOMBU.md) пропустила оба способа записи MessagePack. На четырёх отдельных входах штатная настройка сохранила все значения и их типы. При подстановке другой настройки появились ошибка чтения и незаметная замена байтов на текст. Сам Kombu явно выбирает штатный вариант. [Таблица](Statistics/Diagnostics/kombu_receivers.csv) показывает результаты подстановки в этом эксперименте.

**Когда текст важнее значения.** В [проверке HTTPX](../../revision/intent/HTTPX.md) два публичных примера при переходе между версиями потеряли по одному пробелу. Приложение получило другие байты, а после разбора JSON значения совпали. В этом примере точное сравнение строк чувствительнее сравнения данных.

## Сколько заданий выполнено

{table}

Здесь учтены новые запросы, включая контрольные. Повторы проверяют стабильность. Число проектов остаётся равным 30. При загрузке Rnj-1 потребовалась техническая поправка. Профиль не прошёл один из шести контрольных порогов. В основной оценке он сохранён по плану. Если считать все его ответы отсутствующими, данных недостаточно для вывода по исходному критерию. Анализ 5 760 старых ответов в эти суммы не входит.

{extra_reading(st.d)}

## Отдельная выборка GitHub

Из 700 позиций обработано {plan}, полностью просканировано {n}. В группе E критериям соответствовали {main['projects']} проектов и {fmt(main['unique'])} вариантов ожидаемого JSON. Новые позиции дали {later['projects']} из этих проектов. В этой части отдельно 95%-й интервал разницы включает ноль. Средняя ошибка сравнения байтов составила {comma(main['C_pct'])}% для компактного формата и {comma(main['adaptive_pct'])}% при выборе формата по другим тестам проекта. После исключения общих тестовых файлов преимущество сохранилось. В более строгой проверке перенос на другой файл менее убедителен. При повторном получении выбранных ревизий совпали {same} из {len(recheck)} результатов извлечения. [Подробности и исключения](Statistics/Repositories/FINDINGS.md). В этом анализе модели не редактировали репозитории.

**Как проверили расчёты на реальных версиях HTTPX.** В [сравнении двух версий](Statistics/Diagnostics/httpx_public_summary.csv) восстановили содержимое {bodies['measured']} из {bodies['planned']} ожидаемых значений в трёх группах проектов. В {bodies['masked_projects']} из {bodies['complete']} полностью проверенных проектов оба клиента точно совпали с одним ожидаемым результатом, но только один совпал с другим. Из 37 совпадений обеих версий 30 пришлись на пустые объекты или массивы. [После исключения пустых значений и скопированных файлов](Statistics/Diagnostics/httpx_public_pairs.csv) такая пара осталась в {strict['paired']} из {strict['projects']} проектов. В тех же файлах исходной выборки нашлось {requests['measured']} отдельных примеров запросов. У {requests['byte_change']} изменились байты, после разбора все значения совпали. Оба клиента работали с нашим локальным приёмником. [Описание проверки](../../revision/intent/HTTPX_PUBLIC.md) поясняет, чем такой опыт отличается от запуска тестов самих проектов.

## Какие файлы открыть

* [S8](S8_File.zip) содержит данные и код проверки. Распакуйте в пустой каталог и запустите `python3.11 -ISB walkthrough.py` для четырёх примеров. Команда `python3.11 -ISB verify_counts.py` пересчитает главный результат, интервал и повторяемость смены файлов прямо из журналов. [Полный пересчёт](../../revision/intent/REPLAY.md) работает без моделей и интернета. [S9](S9_File.zip) распаковывается отдельно по [инструкции](../../revision/intent/REPOSITORIES.md).
* [Задания и оценка](Benchmark.zip) подходят для нового сравнения после проверки прав. Для независимого пересчёта у авторов есть отдельный архив без готовых итогов. Передавайте его до показа статьи. Участие людей в оценке заданий требует отдельного решения.
* Для [PLOS ONE](PLOS_ONE/Manuscript.docx) и [Vector](Vector/Manuscript_Vector.docx) подготовлены разные комплекты приложений. [Перечень PLOS ONE](PLOS_ONE/upload_manifest.csv) и [перечень Vector](Vector/upload_manifest.csv) указывают путь к каждому файлу относительно своего перечня. У PLOS ONE архивы S2 и S3 разбиты на части с собственными номерами. У Vector это два целых архива. Не смешивайте их. Для Vector заполните отдельно [профиль автора для переписки](Vector/Corresponding_author_profile.docx) и проверьте первую страницу статьи. У PLOS ONE укажите финансирование в системе подачи.
* В локальной папке авторов `Independent` хранится инструкция по передаче архива разработчику. [Сверка возвращённых форм](../../revision/intent/README.md#review-the-editorial-files) выполняется отдельно.
* [Опись для проверки прав](../../revision/intent/RELEASE_REVIEW_RU.md) указывает, где хранятся ответы с пояснениями и какие материалы требуют согласования.
* [Журнал проверки](VERIFICATION.md) показывает, какие измерения и таблицы воспроизведены из приложений. [Сверка рукописи](../../revision/intent/verify_article.py) сопоставляет 149 ячеек пяти таблиц и числа в аннотации с данными CSV.
* [Контрольные суммы публичного комплекта](Public.sha256) проверяются в каталоге Intent командой `env LANG=C LC_ALL=C LC_CTYPE=C shasum -a 256 -c Public.sha256`. [Полный список](Checksums.sha256) дополнительно включает закрытые материалы проверки и пять [воспроизводимых частей архивов для PLOS ONE](../../revision/intent/README.md#review-the-editorial-files).

Публичная регистрация относится только к плану на 30 библиотеках. В репозитории размещены рабочие версии рукописей и писем. Перед подачей в один журнал проверьте авторство, раскрытие использования ИИ, права на данные и полное освобождение от оплаты по [списку для авторов](../../revision/intent/AUTHOR_CHECKS_RU.md).
"""


def release(verify=False):
    """Names are local. Blank rating forms and keys stay outside journal lists."""
    hashes = {}
    built = {}
    for journal in JOURNALS:
        built[OUTPUT / journal / "upload_manifest.csv"] = manifest(journal, hashes)
    built[OUTPUT / "README.md"] = readme()
    for name in ("Explorer.html", "Study.pdf", "Benchmark.zip", "VERIFICATION.md", "Independent/README.md", REVIEW,
                 "Independent/review-1-requests.zip", "Independent/review-2-tests.zip"):
        path = OUTPUT / name
        hashes[path] = file_digest(path)
    check(hashes[OUTPUT / REVIEW] == REVIEW_DIGEST, "masked recount was replaced")
    for name in ("AUTHOR_CHECKS_RU.md", "README.md", "article.md", "supplement.md", "RELEASE_REVIEW_RU.md",
                 "registry_notices.csv", "reply_inventory_earlier.csv", "reply_inventory_new.csv",
                 "notice_inventory.py", "reply_inventory.py", "verify_article.py"):
        path = HERE / name
        hashes[path] = file_digest(path)
    with ZipFile(OUTPUT / "S8_File.zip") as z:
        for name in ("Explorer.html", "Benchmark.zip"):
            check(sha256(z.read(name)).hexdigest() == hashes[OUTPUT / name], "stale S8 " + name)
    with ZipFile(OUTPUT / "S9_File.zip") as z:
        for name in ("timeline.json", "continuation.csv", "audit_commits.csv"):
            check(z.read("results/" + name) == (STAT / "Repositories" / name).read_bytes(),
                  "stale S9 " + name)
    for file, text in built.items():
        hashes[file] = sha256(text.encode("utf-8")).hexdigest()
    parts = {os.path.relpath(p, OUTPUT): h for p, h in hashes.items()}
    built[OUTPUT / "Checksums.sha256"] = "".join(f"{h}  {k}\n" for k, h in sorted(parts.items()))
    built[OUTPUT / "Public.sha256"] = "".join(
        f"{h}  {k}\n" for k, h in sorted(parts.items())
        if not k.startswith(("Independent/", "PLOS_ONE/Supporting/"))
    )
    for file, text in built.items():
        if not verify:
            temp = file.with_suffix(".writing")
            temp.write_bytes(text.encode("utf-8"))
            temp.replace(file)
        check(file.read_bytes() == text.encode("utf-8"), "out of date " + file.name)
    print("Verified" if verify else "Wrote", len(parts), "file hashes, two inventories and author guide")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    release(parser.parse_args().verify)
