Examples
========

Выберите пример по задаче. Полные программы создают и запускают клиента;
замените телефон, ID чатов и пути к файлам своими значениями. Фрагменты
рассчитаны на уже созданный ``client`` из :doc:`getting-started`: добавляйте
регистрацию обработчиков до ``await client.start()``.
``on_start`` выполняется после каждого успешного подключения, включая
reconnect; учитывайте повторный вызов при настройке аккаунта или отправке.

.. rubric:: Примеры по темам

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Задача
     - Где посмотреть
   * - Разделить обработчики по модулям
     - :doc:`router` — подключение и порядок обхода роутеров.
   * - Выбирать события по командам и полям
     - :doc:`filters` — готовые и собственные фильтры, выражения ``F``.
   * - Выполнить общую логику вокруг обработчика
     - :doc:`middleware` — регистрация и вызов middleware.
   * - Собрать диалог из нескольких шагов
     - :doc:`fsm` — полная программа с командой ``/form``, состояниями и данными.
   * - Передать сервис в обработчик
     - :doc:`di` — полная программа с Dishka и командой ``/hello``.

Минимальный echo-клиент
-----------------------

**Полная программа.** После авторизации остается слушать события. На текстовое
сообщение другого пользователя отвечает в том же чате; собственные сообщения
отсекаются фильтром ``~FromMe()``.

.. code-block:: python

   import asyncio

   from pymax import Client, Message
   from pymax.filters import FromMe

   client = Client(phone="+79990000000", work_dir="cache")


   @client.on_message(~FromMe())
   async def echo(message: Message, client: Client) -> None:
       if message.chat_id is None or not message.text:
           return

       await message.answer(f"Вы написали: {message.text}")


   asyncio.run(client.start())

Команды через фильтры
---------------------

**Фрагмент регистрации роутера.** Он создает ``client`` и подключает роутер;
после этого запустите ``await client.start()`` внутри async-функции, как в
:doc:`getting-started`. В уже существующей программе используйте свой клиент
вместо повторного создания.

.. code-block:: python

   from pymax import Client, ClientRouter, Message
   from pymax.filters import Command

   router = ClientRouter()


   @router.on_message(Command("start"))
   async def start(message: Message, client: Client) -> None:
       await message.answer("Привет")


   @router.on_message(Command("me"))
   async def me(message: Message, client: Client) -> None:
       if client.me:
           await message.answer(f"Ваш ID: {client.me.contact.id}")


   client = Client(phone="+79990000000", work_dir="cache")
   client.include_router(router)

После запуска ``/start`` получает ответ «Привет», а ``/me`` — ID текущего
аккаунта, если профиль доступен в ``client.me``. Подробнее: :doc:`filters`.

Отправка фото и файла
---------------------

**Полная программа.** Подготовьте ``image.jpg`` и ``report.pdf`` в рабочей
директории Python и укажите доступный аккаунту чат вместо ``123456``.

.. code-block:: python

   import asyncio

   from pymax import Client, File, Photo

   client = Client(phone="+79990000000", work_dir="cache")


   @client.on_start()
   async def send_files(client: Client) -> None:
       chat = await client.get_chat(123456)
       await chat.answer(
           text="Материалы",
           attachments=[
               Photo(path="image.jpg"),
               File(path="report.pdf"),
           ],
       )


   asyncio.run(client.start())

После подключения ``on_start`` отправляет в чат сообщение «Материалы» с фото
и документом. Клиент продолжает слушать события. Обработчики ``on_start``
вызываются и при reconnect; учитывайте это для повторной отправки.
Источники файлов и ограничения upload описаны в :doc:`files`.

Пользователь по телефону
------------------------

**Фрагмент обработчика.** Добавьте его после создания ``client``, до
``await client.start()``. Замените телефон искомого пользователя.

.. code-block:: python

   from pymax import Client, Message

   @client.on_message()
   async def find_contact(message: Message, client: Client) -> None:
       if message.text == "/find":
           contact = await client.search_by_phone("+79990000000")
           await message.answer(f"ID: {contact.id}")

После запуска сообщение ``/find`` вызывает поиск по телефону и ответ с ID
найденного пользователя. Подробнее: :doc:`users`.

Папки чатов
-----------

**Фрагмент обработчика старта.** Зарегистрируйте его на созданном ``client``
до ``await client.start()`` и замените ID чата.

.. code-block:: python

   from pymax import Client

   @client.on_start()
   async def setup_folder(client: Client) -> None:
       update = await client.create_folder("Работа", [123456])
       print(update.folder_sync)

После подключения создает папку «Работа» с указанным чатом и печатает
``folder_sync`` из ответа. Подробнее: :doc:`account`.

2FA
---

**Фрагмент обработчика старта.** Зарегистрируйте его на созданном ``client``
до ``await client.start()``. Укажите свой пароль и подсказку.

.. code-block:: python

   from pymax import Client

   @client.on_start()
   async def enable_2fa(client: Client) -> None:
       await client.set_2fa(
           password="strong-password",
           hint="мой пароль",
       )

После подключения вызывает настройку 2FA. Подтверждение email и удаление
пароля разобраны в :doc:`auth`.

Загрузка истории при старте
---------------------------

**Фрагмент обработчика старта.** Зарегистрируйте его на созданном ``client``
до ``await client.start()`` и замените ID чата.

.. code-block:: python

   from pymax import Client, Message

   @client.on_start()
   async def load_history(client: Client) -> None:
       messages = await client.fetch_history(
           chat_id=123456,
           backward=20,
       )
       for message in messages or []:
           print(message.id, message.text)

После подключения запрашивает историю с ``backward=20`` и печатает ID и текст
полученных сообщений. Подробнее: :doc:`messages`.

Raw payload для диагностики
---------------------------

**Фрагмент обработчика.** Зарегистрируйте его на созданном ``client`` до
``await client.start()``.

.. code-block:: python

   from pymax import Client
   from pymax.protocol import InboundFrame

   @client.on_raw()
   async def raw(frame: InboundFrame, client: Client) -> None:
       print("opcode:", frame.opcode)
       print("payload:", frame.payload)

После запуска печатает opcode и payload входящих кадров. Разбор проблем
доставки и валидации событий: :doc:`troubleshooting`.
