"""Local, author-only guide. Render from the exact form, never from a second answer set."""
from html import escape

HEADER = """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>OSF A v2 · Форма от 27 декабря 2026 года</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f6f8;color:#182c40;font:16px/1.55 system-ui,sans-serif}
main{max-width:850px;margin:auto;padding:24px 18px 60px}h1,h2,h3{line-height:1.23}
h1{font-size:clamp(26px,4.8vw,40px);margin:16px 0}h2{margin:38px 0 10px}
h3{font-size:18px;margin:7px 0 12px}a{color:#005990}ol{padding-left:24px}
li{margin-bottom:9px}header{border-top:5px solid #087561;padding-top:14px}
small{color:#456071;font-size:14px}nav{display:flex;flex-wrap:wrap;gap:14px}
article{padding:17px 20px;margin:13px 0;background:white;border:1px solid #dae2e7;border-radius:9px;break-inside:avoid}
article.file-input{border-left:5px solid #b2630e}pre{font:inherit;white-space:pre-wrap;overflow-wrap:anywhere;margin:0;user-select:all}
button{cursor:pointer;border:0;border-radius:6px;font:inherit;font-weight:600;color:white;background:#006452;padding:8px 16px;margin-top:12px}
button:hover{background:#074737}button:focus-visible{outline:3px solid #4075c8;outline-offset:3px}
aside{padding:14px 17px;background:#fff1d4;border-left:4px solid #aa5a12}
@media print{button,nav{display:none}body{background:white}main{padding:0}}
</style></head><body><main id="top"><header><small>OSF A v2 · 27 декабря 2026 · личная копия</small>
<h1>Как перенести план в OSF</h1>
<nav><a href="#meta">Название и описание</a><a href="#form">29 полей</a><a href="#submit">Проверка и отправка</a></nav></header>
<ol><li>Откройте <a href="https://osf.io/" target="_blank" rel="noopener">OSF</a> и войдите. В разделе <b>My OSF → My Registrations</b> проверьте записи и черновики. Если эта работа уже зарегистрирована, остановитесь. Существующую XQ6EU оставьте без изменений.</li>
<li>Для новой записи нажмите <b>Add a Registration</b>. На вопрос об использовании существующего проекта выберите <b>No</b>. Выберите <b>OSF Preregistration → Create Draft</b>. Если уже есть подходящий отдельный черновик, откройте его через Drafts и полностью сверьте содержимое.</li>
<li>Перенесите метаданные и ответы ниже. Кнопки только копируют текст. Если браузер ограничивает копирование, нажмите на текст и используйте ⌘C. Вставляйте через ⌘V. В OSF сохраняйте изменения и переходите дальше через Next.</li></ol>
<aside>Черновик можно заполнить сегодня. Перед отправкой проверьте <a href="AUTHOR_DECISIONS.md">11 решений</a>, права, предыдущий доступ и точный состав материалов. Согласование относится к версии от 27 декабря. Не загружайте эту страницу, внешний ZIP или личные документы.</aside>
<h2 id="meta">Метаданные</h2>
<p>Авторы, их роли, аффилиации, лицензия и дисциплины требуют вашего выбора. Указывайте только подтверждённые данные. В поле Subjects ищите Software Engineering или Computer Science. Теги добавляйте по одному.</p>"""

FOOTER = """<h2 id="submit">Проверка и отправка</h2>
<ol><li>На странице <b>Review</b> проверьте метаданные и все ответы. В Starting and stopping rules окно A должно начинаться 2026-12-27. В последнем ответе сохраните все семь хешей. В форме должно остаться ровно шесть ZIP из UPLOAD_ONLY этой версии, каждый в своём поле.</li>
<li>Если подтверждения получены и публикация допустима, нажмите <b>Register → Continue → Make registration public immediately → Submit</b>. Решение о публикации принимает автор. Эмбарго несовместимо с выбранным сроком публичной сверки, если запись останется закрытой.</li>
<li>Проверьте письмо OSF. Для ускорения одобрения каждый администратор подтверждает запись. Пока статус Pending, не считайте её публичной. Проверьте статус Accepted и доступ без входа. Сохраните URL, DOI, копию ответов, фактические времена подачи, одобрения, публичного доступа и сверки в UTC. Скачайте шесть ZIP обратно и сверьте хеши по последнему полю.</li></ol>
<aside>Все четыре этапа A должны завершиться до 18 января 2027 года, 06:00 по Бишкеку. Даже после публикации A нельзя начинать поиск задач или запускать измерения. Следующее окно подготовки начинается 18 января. Сбор с 1 февраля требует отдельного разрешения. Измерения требуют регистрации B и отдельного разрешения.</aside>
<p><a href="#top">К началу</a> · <a href="REGISTRATION_CHECKLIST.md">Памятка</a> · <a href="OSF_A_V2.txt">Текстовая версия</a> · <a href="https://help.osf.io/article/330-create-a-preregistration" target="_blank" rel="noopener">Руководство OSF</a></p>
</main><script>
for (const b of document.querySelectorAll('button')) {
  b.addEventListener('click', async () => {
    const text = b.previousElementSibling;
    try {
      await navigator.clipboard.writeText(text.textContent);
      b.textContent = 'Скопировано';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(text);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      b.textContent = 'Нажмите ⌘C или Ctrl+C';
    }
    setTimeout(() => { b.textContent = 'Копировать'; }, 3500);
  });
}
</script></body></html>"""


def card(title, text, kind, note):
    button = ('<button type="button" aria-live="polite">Копировать</button>'
              if kind=="long-text-input" else "")
    return (f'<article class="{kind}"><small>{escape(note)}</small><h3>{escape(title)}</h3>'
            f'<pre lang="en">{escape(text)}</pre>{button}</article>')


def render(doc,schema):
    parts=[HEADER]
    for name,val in (("Title",doc["title"]),("Description",doc["description"])):
        parts.append(card(name,val,"long-text-input","Скопируйте текст"))
    parts.append(card("Tags",", ".join(doc["tags"]),"tags","Внесите отдельными тегами"))
    parts.append('<h2 id="form">Ответы по порядку формы</h2><p>Сверяйтесь с английскими заголовками. Номера 344-… служат только для ориентира. Если формулировки или доступные варианты отличаются, остановитесь и проверьте шаблон.</p>')
    for i,(key,field) in enumerate(schema["fields"].items(),1):
        answer=doc["registration_responses"][key]
        kind=field["type"]
        action={"long-text-input":"Скопируйте весь ответ",
                "file-input":"Приложите ZIP из UPLOAD_ONLY без распаковки"}.get(
                    kind,"Выберите только указанный вариант")
        value=answer if isinstance(answer,str) else answer[0]
        parts.append(card(field["label"].strip(),value,kind,f"{i:02d} / 29 · {key} · {action}"))
    return ("\n".join(parts+[FOOTER])+"\n").encode("utf-8")
