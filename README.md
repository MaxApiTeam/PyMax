# PyMax

Python-библиотека для Max API.

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Package](https://img.shields.io/badge/package-maxapi--python-orange.svg)](https://pypi.org/project/maxapi-python/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/maxapi-python?period=total&units=INTERNATIONAL_SYSTEM&left_color=BLACK&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/maxapi-python)

> [!WARNING]
> PyMax использует неофициальный внутренний API Max. API может измениться без
> предупреждения, а использование библиотеки может нарушать условия сервиса.
> Вы используете PyMax на свой риск; авторы и контрибьюторы не несут
> ответственности за блокировки аккаунтов, потерю данных или другие последствия.

## Что это

**PyMax** - асинхронная Python-библиотека для внутреннего API Max. Она умеет
авторизоваться в аккаунте, слушать события, отправлять сообщения, работать с
чатами, пользователями, файлами, сессиями и доменными типами Max через TCP или
WebSocket.

## Возможности

- Авторизация по телефону и SMS-коду через `Client`.
- QR-авторизация web-клиента через `WebClient`.
- Роутеры, составные фильтры, middleware, `on_start`, raw-события и typed events.
- FSM для диалогов и необязательная интеграция с Dishka.
- Сообщения: отправка и планирование, ответы, реакции, pin, read, delete и история.
- Комментарии к постам каналов и нажатия inline-кнопок ботов.
- Сторис: фото и видео, лента, реакции и статистика просмотров.
- Чаты, группы, участники, invite-ссылки и настройки групп.
- Пользователи, контакты, профиль, папки, активные сессии и 2FA.
- Вложения: `Photo`, `File`, `Video`, `Voice`, `VideoNote`.
- Выбор версии mobile-клиента с локальным или обновляемым каталогом fingerprints.
- SQLite-сессии, sync-state, reconnect и debug-логи.
- Pydantic-модели и удобные domain-объекты.

## Установка

Требуется Python 3.10 или новее.

```bash
pip install -U maxapi-python
```

Через `uv`:

```bash
uv add -U maxapi-python
```

Напрямую из репозитория:

```bash
pip install git+https://github.com/MaxApiTeam/PyMax.git
```

## Быстрый старт

`Client` использует TCP-соединение. При первом запуске PyMax попросит SMS-код
и сохранит сессию в SQLite-файл; дальше этот файл используется автоматически.
Ниже полная программа: замените телефон своим номером.

```python
import asyncio

from pymax import Client, Message
from pymax.filters import Command

client = Client(
    phone="+79990000000",
    work_dir="cache",
    session_name="main.db",
)


@client.on_start()
async def on_start(client: Client) -> None:
    print("Клиент запущен")
    print("Ваш ID:", client.me.contact.id if client.me else "unknown")


@client.on_message(Command("start"))
async def on_message(message: Message, client: Client) -> None:
    print(message.chat_id, message.sender, message.text)

    if message.chat_id is not None and message.text:
        await message.answer("Привет от PyMax")


async def main() -> None:
    await client.start()


if __name__ == "__main__":
    asyncio.run(main())
```

Отправьте `/start`, чтобы вызвать обработчик.

## WebClient

`WebClient` использует WebSocket и QR-авторизацию. Ниже полная программа:

```python
import asyncio

from pymax import WebClient

client = WebClient(work_dir="cache", session_name="web.db")


@client.on_start()
async def on_start(client: WebClient) -> None:
    print("Web-клиент запущен")


asyncio.run(client.start())
```

## Роутеры

Обработчики можно регистрировать на клиенте или вынести в отдельный роутер.
Первые аргументы handler-а — событие и клиент: `(event, client)`.
Фрагмент ниже создает клиента и подключает роутер. Затем вызовите
`await client.start()` внутри async-функции, как в быстром старте выше.

```python
from pymax import Client, ClientRouter, Message
from pymax.filters import Command

router = ClientRouter()


@router.on_message(Command("start"))
async def start(message: Message, client: Client) -> None:
    await message.answer("Готово")


client = Client(phone="+79990000000", work_dir="cache")
client.include_router(router)
```

После запуска команда `/start` получает ответ «Готово».

## Куда дальше

- [Getting Started](docs/getting-started.rst) - первый запуск и сессии.
- [Client](docs/client.rst) - выбор клиента и обзор его API.
- [Жизненный цикл](docs/client-lifecycle.rst) - подключение, reconnect и завершение.
- [Сессии](docs/sessions.rst) - хранение token и sync-state.
- [Авторизация клиента](docs/client-auth.rst) - SMS, QR и повторный вход.
- [Router](docs/router.rst) - роутеры, порядок обработчиков и raw events.
- [Фильтры](docs/filters.rst) и [middleware](docs/middleware.rst) - выбор событий
  и общая логика обработчиков.
- [FSM](docs/fsm.rst) - состояния и данные диалога.
- [DI и Dishka](docs/di.rst) - зависимости обработчиков.
- [Examples](docs/examples.rst) - полные программы и фрагменты по задачам.
- [Messages](docs/messages.rst) - сообщения, реакции, история и вложения.
- [Stories](docs/stories.rst) - публикация и чтение сторис.
- [Files](docs/files.rst) - отправка и скачивание файлов.
- [FAQ](docs/faq.rst) и [Troubleshooting](docs/troubleshooting.rst) - частые
  проблемы.

Опубликованная документация:

- [docs.pymax.org](https://docs.pymax.org/)
- [DeepWiki](https://deepwiki.com/MaxApiTeam/PyMax)

## Разработка

```bash
uv sync --all-groups
uv run pre-commit install
uv run pre-commit run --all-files
uv run pytest
uv run python -c "import pymax; print(pymax.__all__)"
uv run sphinx-build -b html docs docs/_build/html
```

Для работы только над документацией достаточно `uv sync --group docs`.
Группа `docs` включает Dishka для генерации справочника интеграции. Sphinx
сообщает о проблемах сборки в предупреждениях. Для полной проверки ссылок
на типы и объекты используйте строгий режим:

```bash
uv run sphinx-build -n -W --keep-going -b html docs docs/_build/html
```

В сгенерированном справочнике пока остаются неразрешённые ссылки на часть
типов, поэтому строгая проверка завершается с ошибкой даже при успешной
генерации HTML. Эти предупреждения не отключены. Для внешних ссылок на Python
Sphinx также нужен доступ к `docs.python.org`.

## Ссылки

- [GitHub](https://github.com/MaxApiTeam/PyMax)
- [PyPI](https://pypi.org/project/maxapi-python/)
- [Telegram](https://t.me/pymax_news)

## Лицензия

Проект распространяется под лицензией MIT. Подробности см. в [LICENSE](LICENSE).

## Авторы

- [ink](https://github.com/ink-developer) - основной разработчик, исследование
  API и документация.
- [noxzion](https://github.com/noxzion) - оригинальный автор проекта.
