Фильтры
=======

Фильтры определяют, какой обработчик получит событие. Передайте экземпляры
``pymax.filters.Filter`` в декоратор :doc:`роутера <router>`; их ``__call__``
получает ``event`` и ``client`` и возвращает ``bool`` или awaitable с
результатом ``bool``. Сигнатуры готовых классов приведены в
:doc:`api/filters`.

Примеры ниже показывают отдельные варианты регистрации до запуска клиента.
Для каждого создайте отдельный ``ClientRouter`` и используйте импорты
``Client``/``Message``, как в примере собственного фильтра. Подключение
роутера описано в :doc:`router`, полный запуск — в :doc:`getting-started`.

Готовые фильтры
---------------

* ``Command("start")`` — команда ``/start`` в первом слове текста,
  в том числе с аргументами;
* ``Reply()`` и ``Forwarded()`` — ответ и пересланное сообщение;
* ``FromMe()`` — сообщение текущего пользователя;
* ``HasAttachment(PhotoAttachment)`` — наличие хотя бы одного вложения
  указанного типа из ``pymax.types``. Можно передать несколько типов
  входящих вложений; классы файлов для отправки здесь не подходят.

У ``Command`` можно задать другой префикс, например
``Command("start", prefix="!")`` или ``prefix=("/", "!")``.

Свой фильтр
-----------

Наследуйтесь от ``Filter`` и реализуйте проверку:

.. code-block:: python

   from pymax import Client, ClientRouter, Message
   from pymax.filters import Filter

   router = ClientRouter()


   class HasText(Filter[Message, Client]):
       def __call__(self, message: Message, client: Client) -> bool:
           return bool(message.text)


   @router.on_message(HasText())
   async def handle(message: Message, client: Client) -> None:
       await message.answer("Текст получил")

Метод ``__call__`` также может быть ``async def``. Обычные функции и lambda
вместо экземпляра ``Filter`` не поддерживаются.

Объединение условий
-------------------

Несколько фильтров в декораторе работают как AND: все должны вернуть ``True``.
При первом ``False`` проверка этого обработчика прекращается. Фильтры можно
объединять операторами ``&`` (AND), ``|`` (OR) и ``~`` (NOT):

.. code-block:: python

   from pymax.filters import Command, FromMe, Reply

   @router.on_message((Command("start") | Command("help")) & ~FromMe(), Reply())
   async def command_reply(message: Message, client: Client) -> None:
       await message.answer("Команда в ответе")

Этот обработчик принимает команды ``/start`` и ``/help`` в ответе на сообщение,
если отправитель — не текущий пользователь. В ``&`` правая проверка не
выполняется после ``False`` слева; в ``|`` — после ``True`` слева.

Обработчики проверяются в порядке регистрации. После совпадения фильтров
и успешного завершения выбранной middleware-цепочки остальные обработчики
того же типа в этом роутере пропускаются. Если исключение обработал
``on_error``, проверка продолжается со следующего обработчика. Порядок обхода
дочерних роутеров и границы обработки ошибок описаны в :doc:`router`.

.. _magic-filters:

Magic-фильтры
-------------

``F`` из ``pymax.filters`` строит проверки поддерживаемых полей ``Message``
и ``Chat``:

.. code-block:: python

   from pymax.filters import F

   @router.on_message((F.message.sender == 123456) & F.message.text.contains("привет"))
   async def greeting(message: Message, client: Client) -> None:
       await message.answer("Привет")

Сравнения при объединении берите в скобки. Используйте ``&``, ``|`` и ``~``,
а не Python-операторы ``and``, ``or`` и ``not``.

Доступные пути
~~~~~~~~~~~~~~

``F.message`` применяется к событию ``Message`` и предоставляет следующие
поля:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Вид поля
     - Имена после ``F.message.``
   * - Текстовые
     - ``text``, ``type``, ``status``
   * - Числовые
     - ``id``, ``chat_id``, ``sender``, ``time``, ``cid``,
       ``prev_message_id``, ``unread``, ``mark``
   * - Остальные
     - ``attaches``, ``stats``, ``reaction_info``, ``options``, ``ttl``,
       ``elements``

``F.chat`` применяется к событию ``Chat`` и предоставляет следующие поля:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - Вид поля
     - Имена после ``F.chat.``
   * - Текстовые
     - ``type``, ``status``, ``title``, ``base_raw_icon_url``,
       ``base_icon_url``, ``link``, ``access``, ``description``
   * - Числовые
     - ``id``, ``owner``, ``last_event_time``, ``last_delayed_update_time``,
       ``last_fire_delayed_error_time``, ``created``, ``new_messages``,
       ``restrictions``, ``participants_count``, ``join_time``,
       ``invited_by``, ``modified``, ``messages_count``, ``prev_message_id``,
       ``cid``
   * - Остальные
     - ``participants``, ``options``, ``has_bots``, ``admin_participants``,
       ``admins``
   * - Вложенные сообщения
     - ``last_message``, ``pinned_message`` — с теми же полями,
       что перечислены для ``F.message``

Например, ``F.chat.last_message.text`` проверяет текст последнего сообщения
чата, а ``F.chat.pinned_message.sender`` — автора закрепленного сообщения.
Вложенные контейнеры ``F.chat.last_message`` и ``F.chat.pinned_message``
сами проверяют наличие сообщения; для операций с полем выберите его имя.
``F.chat`` не обращается к чату сообщения в ``on_message``: для него нужен
сам объект ``Chat``, например в ``on_chat_update``.

Произвольный доступ к атрибутам моделей через ``F`` не поддерживается.
У ``Message`` есть поля ``post_id``, ``link`` и ``delayed_attributes``,
но путей ``F.message.post_id``, ``F.message.link`` и
``F.message.delayed_attributes`` нет. Для ответа и пересылки используйте
``Reply``/``Forwarded``, для других проверок таких полей — собственный
``Filter``. Дальнейший доступ вроде ``F.message.stats.views`` также
не поддерживается.

Операции с полями
~~~~~~~~~~~~~~~~~

Ссылка на конечное поле без сравнения проверяет его истинность, например
``F.message.text`` — непустой текст. Все такие ссылки поддерживают ``==``,
``!=``, ``is_none()`` и ``is_empty()``. ``is_none()`` проверяет именно
``None``, а ``is_empty()`` — равенство пустому списку ``[]``.

Для текстовых полей доступны ``contains()``, ``startswith()`` и
``endswith()``. По умолчанию они учитывают регистр; параметр
``ignore_case=True`` включает поиск без учета регистра. Для числовых полей доступны
``<``, ``<=``, ``>``, ``>=`` и ``between(minimum, maximum)`` с включенными
границами. Текстовые операции не совпадают с нетекстовым значением,
а числовые — с нечисловым значением или ``bool``.

.. code-block:: python

   no_attachments = F.message.attaches.is_empty()
   unknown_sender = F.message.sender.is_none()
   private_chat = F.chat.type == "DIALOG"
   greeting_text = F.message.text.contains("привет", ignore_case=True)
   recent_id = F.message.id.between(100, 200)

Фильтр проверяет и тип события: ``F.message`` применяется к ``Message``,
``F.chat`` — к ``Chat``. Сравнение поля на событии другого типа возвращает
``False``.

Dispatcher сам ожидает async-результат. При ручном вызове составного фильтра
тоже нужен ``await``. Следующий фрагмент выполняйте внутри ``async def``
с полученными ``message`` и ``client``:

.. code-block:: python

   text_from_sender = (F.message.sender == 123456) & F.message.text
   matched = await text_from_sender(message, client)
