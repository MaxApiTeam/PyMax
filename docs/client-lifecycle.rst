Жизненный цикл и reconnect
==========================

Выберите способ подключения: ``start()`` поддерживает длительную работу с reconnect,
а ``connect()`` возвращает управление после одного подключения. Примеры ниже —
фрагменты async-программы с уже созданным ``client`` из :doc:`client`.

Подготовка подключения
----------------------

1. PyMax подготавливает конфигурацию и загружает сохраненную сессию.
2. ``Client`` открывает TCP-соединение с Max.
3. Выполняется handshake с ``device_id`` из сессии или конфигурации.
4. Если сессии нет, запускается авторизация.
5. Клиент делает login и получает профиль, список чатов и sync-state.
6. Планируются ``on_start``-обработчики.
7. Клиент слушает входящие события, пока соединение не закрыто.

``on_start`` выполняется в отдельной задаче. Завершения обработчика клиент не ждет:
инициализацию, от которой зависят обработчики сообщений, выполните до запуска
клиента. При reconnect ``on_start`` запускается после каждого успешного login.

.. _client-run-modes:

Жизненный цикл
--------------

1. Вы создаете ``Client`` или ``WebClient``.
2. Регистрируете handler-ы и подключаете роутеры.
3. Вызываете ``await client.start()`` или ``await client.connect()``.
4. PyMax открывает соединение, делает handshake и login.
5. После login доступны ``client.me`` и ``client.chats``.
6. Вызывается ``on_start``.
7. Клиент слушает события до закрытия соединения или отмены задачи.

``start()`` - long-running режим с автоматическим reconnect. Метод не
возвращается, пока соединение не закрыто штатно или задача не отменена.

``connect()`` выполняет один цикл подключения и login, запускает
``on_start``-обработчики и возвращается, оставляя соединение открытым.
Обработчики выполняются в отдельных задачах: возврат из ``connect()`` не
означает, что они уже завершились. Приложение само выполняет работу и затем
вызывает ``stop()`` или ``close()``; reconnect loop этот метод не запускает.

.. code-block:: python

   await client.connect()
   try:
       await client.send_message(chat_id=123456, text="Готово")
   finally:
       await client.close()

После успешного запуска состояние соединения доступно через
``client.is_connected``.

Если ``start()`` запущен отдельной задачей, ``stop()`` штатно закрывает
соединение и завершает эту задачу без ``CancelledError``:

.. code-block:: python

   import asyncio

   task = asyncio.create_task(client.start())
   # ... работа приложения ...
   await client.stop()
   await task

.. _client-login-data:

Данные после login
------------------

После успешного login клиент хранит несколько кешей, которые пришли от Max:

``client.me``
   Профиль текущего аккаунта.

``client.chats``
   Чаты из login/sync. Это не гарантированно полный список всех чатов.

``client.contacts``
   Контакты из login/sync. Элементы могут быть ``None``, если Max прислал
   неполные данные.

``client.messages``
   Сообщения, которые пришли вместе с login/sync, сгруппированные по ID чата.

Для актуализации используйте явные методы: ``fetch_chats()``, ``get_chat()``,
``get_users()``, ``fetch_users()`` и ``fetch_history()``.

После handshake можно проверить, требует ли Max обновления версии приложения:

.. code-block:: python

   @client.on_start()
   async def on_start(client: Client) -> None:
       if client.is_update_available():
           print("Для выбранной версии приложения доступно обновление")

.. _client-reconnect:

Reconnect
---------

По умолчанию reconnect включен. Если соединение падает из-за сетевой ошибки,
``start()`` закрывает соединение, ждет ``reconnect_delay`` секунд и повторяет
подключение с login.

Регистрации обработчиков и middleware, а также данные FSM в памяти
сохраняются при reconnect того же клиента. ``on_start`` вызывается после
каждого успешного подключения. Завершение процесса очищает FSM в памяти.

Если сервер отозвал login token, ``ExtraConfig(relogin=True)`` по умолчанию
сбрасывает текущую сессию и запускает авторизацию заново. Значение ``False``
отключает этот автоматический сброс. Если новый token тоже отклонен, ошибка
передается вызывающему коду без повторного автоматического запроса авторизации.

Перед повторным подключением можно зарегистрировать ``on_disconnect``:

.. code-block:: python

   @client.on_disconnect()
   async def disconnected(exc: Exception, reconnect: bool, delay: float) -> None:
       print("connection lost:", exc, reconnect, delay)

Отключить reconnect:

.. code-block:: python

   from pymax import Client, ExtraConfig

   client = Client(
       phone="+79990000000",
       extra_config=ExtraConfig(reconnect=False),
   )

Справочник и диагностика
-------------------------

Сигнатуры: :meth:`pymax.Client.start`, :meth:`pymax.Client.connect`,
:meth:`pymax.Client.stop` и :meth:`pymax.Client.close`. Для ``WebClient``
действуют те же режимы. Ошибки соединения разбираются в :doc:`troubleshooting`.
