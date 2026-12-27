Версия приложения и устройство
==============================

Эти настройки относятся к созданию клиента. Для первого запуска достаточно
значений по умолчанию из :doc:`getting-started`.

.. _client-version:

Версия mobile-клиента
---------------------

``Client`` связывает выбранную ``app_version`` с соответствующими build number
и fingerprint. Разрешение версии происходит при ``connect()`` или ``start()``,
а не при создании объекта клиента.

.. code-block:: python

   from pymax import Client
   from pymax.versions import VersionCatalog

   client = Client(
       phone="+79990000000",
       app_version="26.28.0",
       catalog=VersionCatalog(remote=True),
   )

Обычный ``VersionCatalog()`` использует только данные, поставляемые вместе с
PyMax. При ``remote=True`` метод ``load()`` загружает свежий каталог с
``hashes.pymax.org`` и добавляет его записи поверх встроенных. Сетевые,
HTTP- и validation-ошибки удаленного каталога не скрываются и возникают во
время ``connect()``/``start()``.

Если выбранной версии нет в итоговом каталоге, PyMax выбрасывает
``VersionNotFoundError``. Пользовательский ``ExtraConfig.user_agent`` не
отменяет проверку ``app_version``: fingerprint для версии всё равно должен
существовать.

.. _client-device:

Тип устройства
---------------

``Client`` по умолчанию использует ``DeviceType.ANDROID``. Если нужно
поменять тип устройства, передайте ``device_type`` через ``ExtraConfig``:

.. code-block:: python

   from pymax import Client, ExtraConfig
   from pymax.api.session.enums import DeviceType

   client = Client(
       phone="+79990000000",
       work_dir="cache",
       extra_config=ExtraConfig(device_type=DeviceType.IOS),
   )

Для ``Client`` доступны ``ANDROID``, ``IOS`` и ``DESKTOP``. Практический
нюанс: ``authorize_qr_login()`` подтверждает QR-вход только из mobile-режима,
поэтому для него используйте ``ANDROID`` или ``IOS``. С ``DESKTOP`` этот метод
не работает.

``WebClient`` сам использует ``DeviceType.WEB``. Параметр
``ExtraConfig.device_type`` относится к ``Client`` и не меняет тип устройства
``WebClient``.

Справочник
-----------

:class:`~pymax.versions.VersionCatalog`, :class:`~pymax.ExtraConfig`,
:class:`~pymax.api.session.enums.DeviceType`.
