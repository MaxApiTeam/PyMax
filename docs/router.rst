Router
======

Что это
-------

Роутер хранит обработчики. Когда приходит новое событие, PyMax определяет его
тип, проверяет фильтры и вызывает подходящие handler-ы.

Примеры на этой странице — отдельные фрагменты регистрации до запуска
клиента. В блоках без создания ``client`` или ``router`` используйте клиент
или роутер вашего приложения. Полный запуск программы показан
в :doc:`getting-started`, сигнатуры декораторов — в :doc:`api/router`.

Зачем нужен
-----------

Можно писать обработчики прямо на клиенте:

.. code-block:: python

   from pymax import Client, Message

   client = Client(phone="+79990000000", work_dir="cache")


   @client.on_message()
   async def any_message(message: Message, client: Client) -> None:
       print(message.text)

А можно разнести логику по роутерам:

.. code-block:: python

   from pymax import Client, ClientRouter, Message
   from pymax.filters import Command

   router = ClientRouter()


   @router.on_message(Command("start"))
   async def start_command(message: Message, client: Client) -> None:
       await message.answer("Готово")


   client = Client(phone="+79990000000", work_dir="cache")
   client.include_router(router)

``Router``, ``ClientRouter`` и ``WebRouter``
--------------------------------------------

В PyMax есть один настоящий класс роутера: ``Router``. В
``src/pymax/routers.py`` дополнительно объявлены два alias-а типов:

.. code-block:: python

   ClientRouter = Router[Client]
   WebRouter = Router[WebClient]

Это не отдельные реализации и не разные режимы dispatch. Alias нужен, чтобы
подсказки типов понимали, какой клиент придет вторым аргументом handler-а.

Для ``Client`` можно писать так:

.. code-block:: python

   from pymax import Client, ClientRouter, Message

   router = ClientRouter()


   @router.on_message()
   async def handle(message: Message, client: Client) -> None:
       await message.answer("ok")

Для ``WebClient`` аналогично:

.. code-block:: python

   from pymax import Message, WebClient, WebRouter

   router = WebRouter()


   @router.on_message()
   async def handle(message: Message, client: WebClient) -> None:
       await message.answer("ok")

Корневой и вложенные роутеры
----------------------------

Root router
   Внутренний роутер клиента. Декораторы ``client.on_message()`` и
   ``client.on_start()`` регистрируют обработчики именно в нем. Его не нужно
   создавать руками.

Подключаемый router
   Отдельный ``Router``/``ClientRouter``/``WebRouter``, который вы создаете
   сами и подключаете через ``client.include_router(router)``.

Вложенный router
   Router, подключенный к другому router через ``router.include_router(child)``.
   Dispatch проходит по root router, затем по подключенным роутерам и их детям.

В каждом роутере обработчики одного типа события проверяются в порядке
регистрации. По умолчанию после первого совпадения фильтров и успешного завершения
middleware-цепочки для выбранного обработчика остальные обработчики этого
типа в том же роутере пропускаются. Если фильтр, middleware или обработчик
выбросил исключение и ``on_error`` обработал его, проверка продолжается
со следующего обработчика того же роутера. Необработанная ошибка
продолжает распространяться.

После обработки в родительском роутере событие передается дочерним:
успешный обработчик родителя не останавливает их обход. Обработчик без
фильтров подходит всегда, поэтому общий fallback регистрируйте после
более конкретных обработчиков.

Фильтры роутера и порядок вызовов
----------------------------------

``message_filter`` проверяет новые и изменённые сообщения, ``chat_filter`` —
обновления чата. Каждый из них выполняется один раз перед обработчиками
своего типа. Если фильтр вернул ``False``, PyMax пропускает весь этот роутер
вместе с дочерними. У остальных типов событий, включая raw, своя обработка.

.. code-block:: python

   from pymax import Client, ClientRouter, Message
   from pymax.dispatch.dispatcher import Propagation
   from pymax.dispatch.router import PropagationPolicy
   from pymax.filters import F

   router = ClientRouter(
       message_filter=F.message.chat_id == 100,
       propagation=PropagationPolicy.ALL_MATCHING,
   )


   @router.on_message()
   async def log_message(message: Message, client: Client) -> Propagation:
       print(message.id)
       if message.text == "/stop":
           return Propagation.STOP
       return Propagation.CONTINUE

* ``FIRST_MATCH`` завершает перебор после первого успешного вызова.
* ``ALL_MATCHING`` вызывает все обработчики, прошедшие свои фильтры.
* ``Propagation.CONTINUE`` продолжает перебор даже при ``FIRST_MATCH``.
  ``Propagation.STOP`` завершает его даже при ``ALL_MATCHING``.
  Оба результата действуют только в текущем роутере. Дочерние роутеры
  проверяются отдельно.

При наличии middleware диспетчер получает результат всей цепочки.
Для передачи решения обработчика возвращайте ``return await call_next(event)``.

Фильтры
-------

Готовые и собственные фильтры, их объединение и примеры регистрации
вынесены в :doc:`filters`. Сигнатуры классов: :doc:`api/filters`.

Magic-фильтры
~~~~~~~~~~~~~

Поддерживаемые поля ``F.message`` и ``F.chat``, операции и ограничения
описаны в :ref:`magic-filters`.

Middleware
----------

Регистрация, порядок вызовов и остановка middleware-цепочки описаны
в отдельном руководстве :doc:`middleware`.

Почему handler принимает event и client
---------------------------------------

Первые два аргумента handler-а всегда ``event`` и ``client``. Это сделано, чтобы
один и тот же router можно было подключить к разным клиентам, а внутри handler
всегда был доступ к API-методам клиента.

.. code-block:: python

   from pymax import Client, Message

   @client.on_message()
   async def on_message(message: Message, client: Client) -> None:
       await message.answer("ok")

Handler может быть синхронным или асинхронным. Дополнительные обязательные
параметры разрешаются по аннотации типа: встроенный ``FSMContext`` описан
в :doc:`fsm`, подключение зависимостей через Dishka — в :doc:`di`.
У ``on_start``, ``on_error`` и ``on_disconnect`` свои сигнатуры, показанные ниже.

``on_start``
------------

После успешного подключения, авторизации и login PyMax запускает
``on_start`` в отдельных задачах. В них уже доступны ``client.me`` и
``client.chats``.

.. code-block:: python

   from pymax import Client

   @client.on_start()
   async def started(client: Client) -> None:
       print(client.me)

``connect()`` не ждет завершения этих задач; обработка входящих событий
также не ожидает их окончания. Поэтому ``on_start`` не служит барьером
инициализации для других обработчиков. Ресурсы, нужные им с первого события,
подготовьте до запуска клиента.

Если включен reconnect, задачи ``on_start`` запускаются после каждого
успешного переподключения. На одном клиенте или роутере можно зарегистрировать
несколько ``on_start``-обработчиков; PyMax запустит каждый из них, не ожидая
завершения предыдущего.

Ошибки handler-ов
-----------------

``on_error`` получает ошибки из фильтров, middleware, обработчиков событий
и ``on_start``. Ошибки распознавания и преобразования входящего frame-а
в типизированное событие возникают до этой границы обработки.

.. code-block:: python

   from pymax import Client, ClientRouter
   from pymax.dispatch import ErrorContext, ErrorScope

   client = Client(phone="+79990000000", work_dir="cache")


   @client.on_error(scope=ErrorScope.GLOBAL)
   async def on_err(e: Exception, ctx: ErrorContext[Client]) -> None:
       print(ctx.event_type, ctx.router, e)


   router = ClientRouter()


   @router.on_error(scope=ErrorScope.LOCAL)
   async def router_error(e: Exception, ctx: ErrorContext[Client]) -> None:
       print("router failed:", e)


   client.include_router(router)

``ErrorScope.GLOBAL`` получает ошибки из всего дерева подключенных роутеров.
``ErrorScope.LOCAL`` получает только ошибки того router-а, на котором
зарегистрирован error-handler.

PyMax вызывает все подходящие error-handler-ы в порядке обхода роутеров.
Если они завершились успешно, исходная ошибка считается обработанной.
Если ни одного error-handler-а нет или один из них сам упал, исходная ошибка
продолжит распространяться.

Если упал общий фильтр роутера, обработчик ещё не выбран и
``ctx.handler`` равен ``None``. После обработки ошибки PyMax пропускает
этот роутер вместе с дочерними и продолжает обход соседних роутеров.

После обработанной ошибки фильтра отдельного обработчика, middleware
или самого обработчика PyMax
проверяет следующий обработчик того же типа в том же роутере. Правило первого
совпадения останавливает этот перебор только после успешного завершения
выбранной middleware-цепочки. Затем продолжается обход дочерних роутеров.

Отключение
----------

``on_disconnect`` вызывается при сетевой ошибке перед reconnect или перед
пробросом ошибки, если reconnect отключен.

.. code-block:: python

   @client.on_disconnect()
   async def disconnected(exc: Exception, reconnect: bool, delay: float) -> None:
       print(exc, reconnect, delay)

Raw events
----------

``on_raw`` получает исходный ``InboundFrame`` для каждого входящего frame-а,
переданного в dispatch. Он вызывается после типизированной обработки, в том
числе когда тип события неизвестен или его распознавание, преобразование либо
обработка завершились ошибкой.

.. code-block:: python

   from pymax import Client
   from pymax.protocol import InboundFrame

   @client.on_raw()
   async def raw(frame: InboundFrame, client: Client) -> None:
       print(frame.opcode, frame.payload)

Другие события
--------------

Декоратор определяет тип первого аргумента handler-а:

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Декоратор
     - Событие
   * - ``on_message()``, ``on_message_edit()``
     - ``Message``
   * - ``on_message_delete()``
     - ``MessageDeleteEvent``
   * - ``on_message_read()``
     - ``MessageReadEvent``
   * - ``on_typing()``
     - ``TypingEvent``
   * - ``on_presence()``
     - ``PresenceEvent``
   * - ``on_reaction_update()``
     - ``ReactionUpdateEvent``
   * - ``on_chat_update()``
     - ``Chat``
   * - ``on_story_update()``
     - ``StoryPreview``
   * - ``on_raw()``
     - ``InboundFrame``

Все они принимают экземпляры ``Filter`` и используют первые два аргумента
``handler(event, client)``. ``on_reaction_update()`` получает как обновления
счетчиков реакций, так и уведомления о реакции текущего пользователя
(opcode 155 и 156). ``on_story_update()`` получает сводное превью сторис
владельца, а не отдельную ``Story``.

Частые ошибки
-------------

Забыли скобки у декоратора
   Нужно писать ``@client.on_message()``, а не ``@client.on_message``.

Handler принимает один аргумент
   Используйте ``async def handler(message: Message, client: Client) -> None: ...``.

Фильтр падает с ошибкой
   Соответствующий handler не будет вызван. Ошибка передается подходящим
   ``on_error``; после ее обработки проверяется следующий handler того же
   роутера. Без обработки ошибка продолжает распространяться.
