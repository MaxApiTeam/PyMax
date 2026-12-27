Middleware
==========

Middleware оборачивает выбранный обработчик события: позволяет выполнить
действия до и после него или остановить вызов. Выбор обработчика фильтрами
и обход роутеров описаны в :doc:`router`, сигнатуры ``Middleware`` и
``MiddlewareNext`` — в :doc:`api/router`.

Регистрация
-----------

``client.add_middleware()`` добавляет middleware в общую цепочку обработчиков
клиента, включая подключенные роутеры. Регистрировать middleware можно до
``connect()`` или ``start()``; регистрация сохраняется при reconnect.

Ниже фрагмент настройки клиента. Добавьте обработчики и запустите клиент,
как в :doc:`getting-started`: перед каждым выбранным обработчиком будет
напечатан тип события.

.. code-block:: python

   from typing import Any

   from pymax import Client
   from pymax.dispatch import DispatchEvent, Middleware, MiddlewareNext

   client = Client(phone="+79990000000")


   class LoggingMiddleware(Middleware[Client]):
       async def __call__(
           self,
           client: Client,
           event: DispatchEvent,
           call_next: MiddlewareNext,
       ) -> Any:
           print(type(event).__name__)
           return await call_next(event)


   client.add_middleware(LoggingMiddleware())

Порядок вызовов
---------------

Middleware выполняются после фильтров, перед подходящим handler-ом. Первое
зарегистрированное middleware входит первым, а выходит последним. Чтобы
продолжить цепочку, вызовите ``await call_next(event)``; этот вызов возвращает
результат следующего шага цепочки.

Middleware оборачивает каждый выбранный обработчик. Если событие подходит
обработчикам в нескольких роутерах, цепочка вызывается для каждого из них.
Внутренние обработчики готовности загрузок выполняются отдельно и через
пользовательскую цепочку не проходят.

Если middleware не вызывает ``call_next``, оставшаяся цепочка и выбранный
обработчик не запускаются. При возврате ``None`` в режиме ``FIRST_MATCH``
перебор прекращается, а в режиме ``ALL_MATCHING`` продолжается. Можно вернуть
``Propagation.STOP`` или ``Propagation.CONTINUE`` явно. Дочерние роутеры
всё равно получат событие.

Если middleware или обработчик выбросил исключение и ``on_error`` обработал
его, PyMax проверяет следующий обработчик того же типа в том же роутере.
Для него фильтры и middleware-цепочка выполняются заново. Необработанная
ошибка продолжает распространяться. Сигнатура и область действия
``on_error`` описаны в :doc:`router`.
