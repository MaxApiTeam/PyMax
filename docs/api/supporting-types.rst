Типы в сигнатурах
=================

Эти типы встречаются в аннотациях методов, моделей и обработчиков.
Создавать внутренние объекты клиента вручную обычно не требуется.

Клиенты и обработчики
---------------------

.. py:data:: ClientT

   Тип клиента, подключившего роутер, например :class:`pymax.WebClient`.
   В middleware этот параметр контравариантен.

.. py:data:: EventT

   Тип события, которое получает фильтр или обработчик.

.. py:class:: pymax.base.BaseClient

   Общая основа :class:`pymax.Client` и :class:`pymax.WebClient`.

.. py:class:: pymax.app.App

   Внутренний объект клиента с подключением, хранилищем сессии и сервисами API.

.. py:class:: pymax.dispatch.router.HandlerDecorator

   Декоратор регистрации обработчика. Сохраняет типы события и клиента.

.. py:data:: pymax.dispatch.router.StartDecorator

   Декоратор обработчика запуска, принимающего подключённого клиента.

.. py:class:: pymax.dispatch.router.HandlerEntry

   Регистрация обработчика с его фильтрами. Доступна через ``ErrorContext.handler``.

.. autoclass:: pymax.dispatch.enums.EventType
   :undoc-members:

.. autoclass:: pymax.protocol.models.InboundFrame

.. autoclass:: pymax.fsm.context.FSMKey

.. autoclass:: pymax.fsm.protocol.FSMStorage
   :undoc-members:

.. py:data:: pymax.integrations.dishka.P

   Параметры функции, которую оборачивает декоратор ``inject``.

.. py:data:: pymax.integrations.dishka.T

   Тип результата функции после внедрения зависимостей.

.. py:class:: dishka.async_container.AsyncContainer

   Асинхронный контейнер Dishka. Создание и подключение описаны в :doc:`/di`.

Фильтры
-------

.. py:class:: pymax.filters.base.PathResolver

   Читает цепочку полей события, например ``last_message.text``.

.. py:class:: pymax.filters.base.IsNoneFilter

   Проверяет значение поля на ``None``.

.. py:class:: pymax.filters.base.IsEmptyFilter

   Сравнивает значение поля с пустым списком.

.. py:class:: pymax.filters.filters.BetweenFilter

   Проверяет попадание числа в заданный интервал, включая границы.

.. py:class:: pymax.filters.filters.ContainsFilter

   Ищет подстроку в тексте.

.. py:class:: pymax.filters.filters.StartsWithFilter

   Проверяет начало строки.

.. py:class:: pymax.filters.filters.EndsWithFilter

   Проверяет конец строки.

Авторизация и синхронизация
----------------------------

.. autoclass:: pymax.auth.models.AuthResult

.. py:class:: pymax.api.auth.types.MissingType

   Тип маркера ``MISSING``. Позволяет отличить пропущенный параметр от явного ``None``.

.. py:class:: pymax.api.models.CamelModel

   Базовая модель параметров запроса. При сериализации переводит имена полей в camelCase.

.. autoclass:: pymax.api.session.payloads.MobileUserAgentPayload

.. autoclass:: pymax.fingerprint.models.ApkBuildFingerprint

.. py:data:: pymax.types.domain.sync.ConfigHash

   Хеш конфигурации в состоянии синхронизации, ``str | int``.

Сообщения и вложения
--------------------

.. py:class:: pydantic.main.BaseModel

   Базовый класс Pydantic для проверки данных и сериализации моделей.

.. autoclass:: pymax.types.domain.base.CamelModel

.. py:data:: pymax.api.messages.service.DateTimeUnion

   Момент времени (``datetime``), задержка (``timedelta``) или Unix time в секундах (``int``).

.. py:data:: pymax.api.messages.service.SendAttachments

   Последовательность исходящих вложений или ``None``. См. :doc:`/files`.

.. py:data:: pymax.types.domain.message.Attachment

   Входящее вложение. Тип выбирается по ``_type``. См. :doc:`/models`.

.. py:data:: pymax.types.domain.message.Link

   Связь с исходным сообщением, ``ReplyLink`` или ``ForwardLink``.

.. py:class:: pymax.types.domain.message.MessageLink

   Общие данные ответа или пересылки, включая исходное сообщение.

.. autoclass:: pymax.types.domain.message.ReplyLink

.. autoclass:: pymax.types.domain.message.ForwardLink

.. autoclass:: pymax.types.domain.message.DelayedAttributes

.. autoclass:: pymax.types.domain.element.ElementAttributes

.. autoclass:: pymax.types.domain.comment.CommentsInfo

.. autoclass:: pymax.types.domain.comment.CommentsInfoUpdate

.. autoclass:: pymax.types.domain.presence.Presence

.. autoclass:: pymax.types.domain.member.Member

.. autoclass:: pymax.types.domain.bots.InitData

.. autoclass:: pymax.types.domain.attachments.keyboards.enums.ButtonType
   :undoc-members:

.. py:class:: pymax.types.domain.attachments.keyboards.inline.InlineKeyboard

   Клавиатура с полем ``buttons``, списком строк кнопок. См. :doc:`/bot-buttons`.

Файлы и события загрузки
------------------------

.. py:class:: pymax.files.base.BaseFile

   Основа исходящих файлов с данными в памяти, путём к файлу или URL.

.. py:class:: pymax.files.base.TimedMediaFile

   Медиафайл с длительностью в миллисекундах.

.. autoclass:: pymax.types.domain.attachments.file.FileRequest

.. autoclass:: pymax.types.domain.attachments.video.VideoRequest

.. autoclass:: pymax.types.events.file.FileUploadSignal

.. autoclass:: pymax.types.events.video.VideoUploadSignal

.. autoclass:: pymax.types.events.voice.AudioUploadSignal
