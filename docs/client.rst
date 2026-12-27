Client
======

Что это
-------

``Client`` и ``WebClient`` - главные объекты библиотеки. Они держат соединение,
авторизацию, локальную сессию, кеш профиля/чатов и методы для API Max.

После запуска клиент остается подключенным, слушает события Max,
отвечает на ping и вызывает обработчики. Полная программа первого запуска:
:doc:`getting-started`.

Как выбрать клиента
-------------------

``Client``
   TCP-клиент с авторизацией по телефону и SMS-коду. Это основной вариант.
   Поддерживает ``device_type`` ``ANDROID``, ``IOS`` и ``DESKTOP``.

``WebClient``
   WebSocket-клиент с QR-авторизацией. В штатной конфигурации работает как
   ``WEB``-устройство.

Жизненный цикл
--------------

Режимы ``start()`` и ``connect()``, остановка и фоновые задачи: :ref:`client-run-modes`.

Данные после login
------------------

Профиль, кеши чатов и контактов, проверка обновления: :ref:`client-login-data`.

Создание клиента
----------------

.. code-block:: python

   from pymax import Client, ExtraConfig

   client = Client(
       phone="+79990000000",
       work_dir="cache",
       session_name="account.db",
       extra_config=ExtraConfig(
           log_level="INFO",
           reconnect=True,
           reconnect_delay=3,
       ),
   )

Параметры, которые чаще всего нужны:

``phone``
   Номер телефона для первой авторизации ``Client``.

``work_dir``
   Директория, где PyMax хранит SQLite-файл сессии. Если путь относительный,
   он считается от текущей рабочей директории процесса Python.

``session_name``
   Имя файла сессии внутри ``work_dir``.

``extra_config``
   Настройки соединения, логов, reconnect, token, хранения сессии,
   device/user-agent и sync.

``app_version``
   Версия Android-клиента, которую ``Client`` использует для user-agent и
   fingerprint. По умолчанию - версия, возвращаемая
   ``VersionCatalog.recommended()``.

``catalog``
   Каталог fingerprints для ``app_version``. По умолчанию используется
   встроенный каталог.

Версия mobile-клиента
---------------------

Выбор версии, fingerprints и ошибки каталога: :ref:`client-version`.

Тип устройства
---------------

``ANDROID``, ``IOS``, ``DESKTOP`` и особенности ``WebClient``: :ref:`client-device`.

Авторизация
-----------

SMS, пароль 2FA и готовый token: :ref:`client-login-options`.

Подтверждение QR-входа
----------------------

Подтверждение ссылки из другого клиента и собственный ``QrHandler``: :ref:`client-confirm-qr`.

.. _client-session-guide:

Сессия и sync-state
-------------------

Содержимое SQLite-сессии, профиль устройства и совместимость store: :ref:`sessions-storage`.

Сессия только в памяти
----------------------

``persist_session=False`` сохраняет сессию при reconnect того же клиента.
После завершения процесса сессия теряется. Подробнее: :ref:`sessions-memory`.

Принудительный sync
-------------------

Получение sync с нуля без удаления token: :ref:`sessions-sync`.

Повторная авторизация
---------------------

Сброс локальной сессии через ``relogin()``: :ref:`sessions-relogin`.

Reconnect
---------

Сохранение состояния, отзыв token и ``on_disconnect``: :ref:`client-reconnect`.

Debug-логи
----------

Используйте ``ExtraConfig(log_level="DEBUG")``. Полная диагностика,
``configure_logging()`` и ``on_raw``: :doc:`troubleshooting`.

Группы методов клиента
----------------------

Методы сообщений, комментариев, сторис, чатов, пользователей и аккаунта
сгруппированы в :doc:`api/methods` вместе со ссылками на руководства.

Частые ошибки
-------------

Ошибки подключения и сессии, работа ``on_start`` и сбор debug-логов:
:doc:`troubleshooting` и :doc:`client-lifecycle`.
