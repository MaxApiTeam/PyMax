Вход и подтверждение QR
=======================

Для первого входа по SMS используйте программу из :doc:`getting-started`.
Ниже показаны варианты конфигурации и фрагменты для уже подключенного клиента.

.. _client-login-options:

Авторизация
-----------

При первом запуске ``Client`` использует ``SmsAuthFlow``. По умолчанию код
запрашивается через консоль. Если на аккаунте включен пароль, можно передать
свой ``password_provider`` или использовать консольный провайдер.

.. code-block:: python

   from pymax import Client, ConsolePasswordProvider

   client = Client(
       phone="+79990000000",
       work_dir="cache",
       password_provider=ConsolePasswordProvider(),
   )

Подробнее про ``SmsCodeProvider``, ``PasswordProvider``, ``QrHandler`` и полный
пользовательский ``AuthFlow`` смотрите в :doc:`auth`.

Если у вас уже есть token, его можно передать через ``ExtraConfig``. Тогда
при отсутствии сохраненной сессии PyMax сохранит этот token и попробует
залогиниться с ним.

.. code-block:: python

   from pymax import Client, ExtraConfig

   client = Client(
       phone="+79990000000",
       work_dir="cache",
       extra_config=ExtraConfig(token="TOKEN"),
   )

.. _client-confirm-qr:

Подтверждение QR-входа
----------------------

``Client`` может подтверждать QR-вход по ссылке через
``authorize_qr_login()``. Это полезно, когда QR-ссылку показал другой клиент
или ваш UI получил ее от ``WebClient``:

.. code-block:: python

   async def confirm_qr(client: Client, qr_link: str) -> None:
       ok = await client.authorize_qr_login(qr_link)
       print("QR подтвержден:", ok)

``Client`` для такого подтверждения должен быть уже авторизован. Также
проверьте ``device_type``: используйте ``ANDROID`` или ``IOS``, не
``DESKTOP``.

Если QR создает ``WebClient``, ссылку можно перехватить в своем
``QrHandler`` и подтвердить ее уже запущенным ``Client``:

.. code-block:: python

   from pymax import Client, WebClient


   class ConfirmQrWithClient:
       def __init__(self, client: Client) -> None:
           self.client = client

       async def show_qr(self, qr_url: str) -> None:
           await self.client.authorize_qr_login(qr_url)


   mobile_client = Client(phone="+79990000000", work_dir="cache")
   # mobile_client должен уже пройти start/login в вашей программе.
   web_client = WebClient(
       work_dir="cache",
       session_name="web.db",
       qr_provider=ConfirmQrWithClient(mobile_client),
   )

Связанные разделы
------------------

Собственные провайдеры SMS, QR и пароля, регистрация и управление 2FA:
:doc:`auth`. Сигнатуры: :class:`pymax.Client`, :class:`pymax.WebClient` и
:meth:`pymax.Client.authorize_qr_login`.
