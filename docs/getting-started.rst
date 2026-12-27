Getting Started
===============

Что это
-------

В этом разделе вы запустите клиента и зарегистрируете обработчик команды
``/start``. Нужны Python и аккаунт Max с доступом к SMS-коду.

Установка
---------

Требуется Python 3.10 или новее.

.. code-block:: bash

   pip install -U maxapi-python

или через uv:

.. code-block:: bash

   uv add -U maxapi-python

Первый клиент
-------------

``Client`` авторизуется по номеру телефона и SMS-коду. При первом запуске
PyMax спросит код в консоли и сохранит сессию в SQLite-файл. При следующих
запусках этот файл используется автоматически.

Это полная программа. Сохраните ее в ``main.py`` и замените номер телефона
на свой. Если аккаунт защищен паролем 2FA, настройте
:ref:`провайдер пароля <client-login-options>`.

.. code-block:: python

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
       print("Запущен:", client.me.contact.id if client.me else "unknown")
       print("Чатов в первом sync:", len(client.chats or []))


   @client.on_message(Command("start"))
   async def on_message(message: Message, client: Client) -> None:
       print(message.chat_id, message.sender, message.text)

       if message.chat_id is not None:
           await message.answer("Привет от PyMax")


   async def main() -> None:
       await client.start()


   if __name__ == "__main__":
       asyncio.run(main())

Запустите программу из терминала:

.. code-block:: console

   python main.py

После авторизации в консоли появятся ID аккаунта и количество чатов из sync.
Программа продолжит работать. Отправьте ``/start`` в доступный этому аккаунту
чат: обработчик выведет сообщение в консоль и ответит «Привет от PyMax».
Для остановки нажмите ``Ctrl+C``.

``Command("start")`` пропускает в обработчик сообщения с командой ``/start``.
Свои условия и объединение проверок описаны в :doc:`filters`, подключение
нескольких обработчиков — в :doc:`router`.

Что происходит при запуске
--------------------------

``client.start()`` подключается к Max, восстанавливает сессию или запускает
авторизацию, затем получает профиль и начальные данные. После этого PyMax
запускает ``on_start`` в отдельной задаче и принимает события.

Подробности handshake, login, остановки и reconnect: :doc:`client-lifecycle`.

Повторный запуск
----------------

Повторный запуск обычно не требует SMS-кода: token, ``device_id`` и sync-state
берутся из файла сессии. Если удалить ``work_dir`` или сам ``session_name``,
PyMax потеряет token и устройство, поэтому авторизацию придется пройти заново.

``work_dir`` - это директория для служебных файлов PyMax. Сейчас в ней хранится
SQLite-сессия. Например, при ``work_dir="cache"`` и
``session_name="main.db"`` файл будет ``cache/main.db``.

WebClient и QR
--------------

``WebClient`` использует WebSocket и QR-авторизацию. Это альтернативная полная
программа: сохраните ее в отдельный файл, запустите и подтвердите QR-вход
в авторизованном приложении Max. При успешном подключении в консоли появится
«Web-клиент запущен». Пример запускает соединение без обработчика сообщений;
обработчик из первого примера можно зарегистрировать и на ``WebClient``.

.. code-block:: python

   import asyncio

   from pymax import WebClient

   client = WebClient(work_dir="cache", session_name="web.db")


   @client.on_start()
   async def on_start(client: WebClient) -> None:
       print("Web-клиент запущен")


   async def main() -> None:
       await client.start()


   asyncio.run(main())

Частые ошибки
-------------

``TypeError: handler() takes 1 positional argument but 2 were given``
   Обработчик сообщения должен принимать ``(event, client)``.

``client.chats`` пустой или содержит мало чатов
   Login возвращает данные sync, а не обязательно все чаты аккаунта.
   Подгрузка и сброс маркера описаны в :doc:`sessions`.

Снова спрашивает SMS
   Проверьте, что не удален ``work_dir/session_name`` и что приложение
   запускается из ожидаемой рабочей директории.

Дальнейшие задачи: :doc:`messages`, :doc:`files`, :doc:`fsm`.
Сигнатуры клиента и обработчиков: :doc:`api/client` и :doc:`api/router`.
