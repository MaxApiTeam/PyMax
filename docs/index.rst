PyMax
=====

PyMax — асинхронная Python-библиотека для неофициального API Max:
авторизация аккаунта, обработка событий, сообщения, чаты и файлы.

.. warning::

   PyMax использует неофициальный внутренний API Max. API может измениться
   без предупреждения, а использование библиотеки остается на вашей
   ответственности.

С чего начать
-------------

Начните с :doc:`getting-started`: установите библиотеку, авторизуйтесь
и получите ответ от своего первого обработчика. Для готовой задачи откройте
нужную главу ниже; для известного метода или типа — :doc:`api/index`.

.. toctree::
   :maxdepth: 1
   :caption: Начало работы

   Первый запуск <getting-started>

.. toctree::
   :maxdepth: 1
   :caption: Решение задач

   Сообщения <messages>
   Комментарии <comments>
   Inline-кнопки ботов <bot-buttons>
   Файлы и вложения <files>
   Сторис <stories>
   Чаты и участники <chats>
   Пользователи и контакты <users>
   Аккаунт и папки <account>
   Вход и QR <client-auth>
   Провайдеры авторизации и 2FA <auth>
   Форматирование текста <formatting>
   Примеры программ и фрагментов <examples>

.. toctree::
   :maxdepth: 1
   :caption: Как устроен PyMax

   Выбор и создание клиента <client>
   client-lifecycle
   sessions
   client-config
   Роутеры и события <router>
   filters
   middleware
   Состояния диалога (FSM) <fsm>
   di
   models

.. toctree::
   :maxdepth: 2
   :caption: Справочник API

   api/index

.. toctree::
   :maxdepth: 1
   :caption: Помощь и обновления

   Диагностика <troubleshooting>
   Частые вопросы <faq>
   releases
