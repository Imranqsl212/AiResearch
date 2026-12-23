# Developer review · Part 2 of 2

**Draft for use only after the study team determines the applicable ethics and consent requirements.** This worksheet is not a consent form. Participation is optional. Leave any item blank or stop at any time. Do not include names, contact details, employers or private code.

Complete and freeze Part 1 first. Keep its descriptions available. Open examples.md and a fresh copy of this part's worksheet.csv. The same U and V labels apply to each item. The check uses a separate input. Eight additional inputs follow. Outputs show JSON values or exception classes. Escape sequences in strings are significant. For non-ASCII or bidirectional writing systems, refer to the characters and their sequence. No code execution is required.

| Column | Question | Allowed codes |
|---|---|---|
| check_distinguishes | Would comparing the two displayed results of Check distinguish the settings? | yes, no, uncertain |
| other_input_distinguishes | Does any of the eight other inputs distinguish the settings? | yes, no, uncertain |
| consequence | How would you characterise the largest difference on the eight inputs for a plausible caller? | none, format, value, context, uncertain |
| sufficient_contract | Does the description specify enough about the caller to decide whether the difference matters? | yes, no, uncertain |

Use **none** for no observable difference, **format** for a change in representation alone and **value** for a different value, type or success versus exception. Use **context** if the answer changes with the consumer or contract. Use **uncertain** if you cannot judge. Formatting can be important in its own right. These categories do not measure severity.

Work independently without consulting other evaluations, AI systems or model outputs. Do not change the first worksheet. Return only this part's worksheet.csv through the agreed private channel after consent, if applicable.

## Краткая инструкция

Откройте эту часть только после сохранения первой. Можно пропускать вопросы и прекратить участие. Сравните результаты U и V для одиночной проверки и восьми других входов. Оцените наиболее существенное различие и достаточно ли сведений о требованиях пользователя. Если вывод зависит от потребителя данных, выберите context. Если оценить не получается, выберите uncertain. Не исправляйте ответы первой части и не добавляйте личные данные.
