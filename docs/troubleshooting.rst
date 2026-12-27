Troubleshooting
===============

.. _troubleshooting-basic:

Базовая диагностика
-------------------

Начинайте с debug-логов. **Фрагмент настройки:** используйте эту конфигурацию
при создании клиента, до его запуска через ``await client.start()``:

.. code-block:: python

   from pymax import Client, ExtraConfig

   client = Client(
       phone="+79990000000",
       work_dir="cache",
       extra_config=ExtraConfig(log_level="DEBUG"),
   )

Если событие не распознается, добавьте raw-handler. **Фрагмент регистрации:**
разместите его после создания ``client``, до ``await client.start()``:

.. code-block:: python

   from pymax import Client
   from pymax.protocol import InboundFrame

   @client.on_raw()
   async def raw(frame: InboundFrame, client: Client) -> None:
       print(frame.opcode, frame.cmd, frame.payload)

После запуска логи показывают этапы подключения и ошибки, а обработчик
печатает opcode, команду и payload входящих кадров. Полный пример запуска:
:doc:`getting-started`.

Для отдельной настройки pretty-логов используйте
:func:`pymax.configure_logging`. Функция учитывает существующую конфигурацию
logging; параметры потока, цвета и ``force`` описаны в :doc:`api/client-config`.

Проблемы запуска
----------------

``No session available for login``
   Login вызван без сохраненной или новой сессии. Обычно это следствие
   неудачной авторизации. Проверьте исходную ошибку и получение token.

``Failed to connect and handshake``
   Проверьте сеть, DNS, VPN/proxy и доступность Max. Если reconnect скрывает
   исходное исключение, временно запустите клиент с ``reconnect=False``.

``Authentication failed: no token received``
   Авторизация завершилась без token. Проверьте SMS-код, пароль 2FA и срок
   действия auth-flow.

``Failed to create auth track``
   Ошибка auth-track запроса, чаще всего при работе с 2FA. Проверьте, что
   клиент авторизован и соединение активно.

.. _troubleshooting-session:

Снова спрашивает код
   Проверьте путь ``work_dir/session_name``. По умолчанию здесь лежит SQLite-файл
   с token, device_id и sync-state. Относительный ``work_dir`` зависит от
   директории, из которой запущен Python. Удаление файла требует новой
   авторизации. Подробнее о сохранении сессии: :doc:`sessions`.

.. _troubleshooting-handlers:

Handlers
--------

Если сообщения не приходят или handler не вызывается, проверьте:

* ``await client.start()`` запущен, соединение активно, а аккаунт видит нужный чат;
* handler зарегистрирован до ``await client.start()``;
* декоратор вызван со скобками: ``@client.on_message()``;
* первые аргументы функции — ``event`` и ``client``;
* собственный фильтр наследует ``Filter`` и принимает ``event`` и ``client``;
  обычная функция вместо экземпляра ``Filter`` не поддерживается;
* фильтры возвращают ``True`` и не завершаются с ошибкой; временно уберите их,
  чтобы проверить регистрацию отдельно;
* более ранний обработчик этого типа в том же роутере не перехватил событие;
* тип события соответствует декоратору;
* нужное событие видно через ``on_raw``;
* в debug-логах нет ошибки валидации payload.

Порядок обхода описан в :doc:`router`, контракт фильтров — в :doc:`filters`.

Если долгий ``on_start`` блокирует остальные события, проверьте его цикл:
async-обработчик выполняется как background task, но должен отдавать управление
event loop. В бесконечном цикле нужен ожидаемый async-вызов, например
``await asyncio.sleep(...)``, и обработка отмены задачи.

.. _troubleshooting-sync:

Sync и чаты
-----------

``client.chats`` — это данные из login/sync, а не полный список чатов аккаунта.
При повторном запуске Max может вернуть только изменения по сохраненному
``chats_sync``. Для догрузки используйте следующий **фрагмент внутри
подключенной async-функции**, например обработчика ``on_start``:

.. code-block:: python

   chats = await client.fetch_chats()
   chat = await client.get_chat(123456)

Первый вызов запрашивает список чатов, второй — конкретный чат. Подставьте
доступный аккаунту ID вместо ``123456``.

Если нужен sync с нуля на следующем login, задайте override. **Фрагмент
конфигурации:** передайте ``extra_config`` в конструктор клиента до
``await client.start()``:

.. code-block:: python

   from pymax import ExtraConfig, SyncOverrides

   extra_config = ExtraConfig(sync=SyncOverrides(chats_sync=-1))

Это переопределяет маркер чатов для следующего login, сохраняя token.
Полное удаление файла сессии тоже сбросит состояние, но потребует новую
авторизацию. Подробнее: :doc:`sessions`.

.. _troubleshooting-validation:

Pydantic validation error
-------------------------

Неизвестный тип вложения сохраняется как ``UnknownAttachment`` и сам по себе
не должен ломать сообщение. Проверьте модель и поле в тексте validation error:
причиной может быть неполный или измененный payload уже известной модели.

Включите ``DEBUG`` и снимите raw payload через ``on_raw``, как показано в
:ref:`troubleshooting-basic`. Обновите PyMax и проверьте, повторяется ли ошибка.
Если да, заведите issue с текстом ошибки и очищенным payload. Не публикуйте
token, телефоны, приватные URL и ID без необходимости.

.. _troubleshooting-upload:

UploadError
-----------

Проверьте, что файл читается, его размер больше нуля, передан ровно один
источник ``path``/``url``/``raw``, а для ``raw`` указано ``name``. Если источник —
URL, проверьте его доступность. Для ``Photo`` также важны расширение и
content-type.

Для ``File`` и обычного ``Video`` после HTTP-upload PyMax ожидает событие
готовности до 60 секунд. Если оно не приходит, включите ``on_raw`` и посмотрите
входящие attach payload-ы. HTTP-upload и ожидание обработки имеют отдельные
таймауты; параметры, поведение ``Voice``/``VideoNote`` и ошибки форматов
разобраны в :doc:`files`.

.. _troubleshooting-reconnect:

Reconnect
---------

При reconnect того же клиента сохраняются обработчики, middleware и FSM в
памяти. ``on_start`` вызывается заново после успешного login. Этот механизм
работает при ``start()``; ``connect()`` самостоятельно не переподключается.

Для диагностики исходной ошибки reconnect можно отключить. **Фрагмент
настройки:** создайте клиента с этой конфигурацией и затем запустите его:

.. code-block:: python

   from pymax import Client, ExtraConfig

   client = Client(
       phone="+79990000000",
       extra_config=ExtraConfig(reconnect=False),
   )

После потери соединения ``start()`` не будет автоматически подключаться
повторно. Жизненный цикл и завершение работы описаны в :doc:`client-lifecycle`.

2FA
---

``set_2fa()`` с email зависает на вводе кода
   Если передан ``email`` и не указан ``email_code_provider``, PyMax использует
   консольный provider. В UI-приложениях передайте собственный async-provider.

``remove_2fa()`` не отключает пароль
   Метод требует текущий пароль 2FA. Включите ``DEBUG``-логи и проверьте, что
   сервер принял проверку пароля и запрос отключения.

Провайдеры кодов и параметры методов: :doc:`auth`.
