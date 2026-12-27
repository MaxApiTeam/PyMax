Исключения
==========

Ошибки API и загрузки
---------------------

.. autoclass:: pymax.PyMaxError

   Общая база для ``ApiError`` и ``UploadError``.

.. autoclass:: pymax.ApiError

   Ошибка в ответе Max на запрос. Доступны атрибуты ``opcode``, ``error``,
   ``message``, ``localized_message``, ``title`` и ``payload``.
   ``payload`` содержит исходные данные ответа с ошибкой. Поля текста могут
   быть ``None``; для вывода пользователю учитывайте это отдельно от
   машинного кода ``error``.

.. autoclass:: pymax.UploadError

   Ошибка подготовки или загрузки вложения: например, не удалось прочитать
   данные, получить upload URL или завершить upload.

Эта иерархия не охватывает все исключения. Проверка аргументов может завершиться
``ValueError``, а ошибки внешних библиотек и сети зависят от вызванного метода.
Перехват ошибок обработчиков событий описан в :doc:`/router`.

Авторизация и каталог версий
----------------------------

* :class:`pymax.PasswordAttemptsExceededError` — исчерпан лимит ввода пароля
  2FA. Наследуется непосредственно от ``Exception``; см. :doc:`auth`.
* :class:`pymax.versions.VersionNotFoundError` — выбранной версии нет в каталоге
  fingerprints. Наследуется от ``ValueError``; см. :doc:`client-versions`.

.. autoclass:: pymax.versions.exceptions.VersionAlreadyExistsError

   Наследуется от ``ValueError``. Возникает при
   :meth:`pymax.versions.VersionCatalog.add`, если версия уже есть и
   ``override=False``.
