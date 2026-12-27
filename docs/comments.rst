Комментарии к постам каналов
============================

Фрагменты ниже выполняются в async-функции после ``await client.connect()``
или внутри обработчика запущенного клиента. Замените ID на свои.

Для комментария нужны два разных ID: ``chat_id`` канала и ``post_id`` поста
в этом канале. ID самого комментария передается как ``message_id``.

.. code-block:: python

   comment = await client.send_comment(
       chat_id=-123456,
       post_id=987654,
       text="Комментарий к посту",
   )
   await client.send_comment(
       chat_id=-123456,
       post_id=987654,
       reply_to=comment.id,
       text="Ответ на комментарий",
   )
   comments = await client.fetch_comments(
       chat_id=-123456,
       post_id=987654,
       backward=30,
   )

Чтобы отправить текст буквально, передайте ``format_text=False`` в
``send_comment()``, ``answer()`` или ``reply()``. Подробнее в :doc:`formatting`.

Для получения конкретных комментариев доступны ``get_comment()`` и
``get_comments()``. Редактирование, удаление и реакции также принимают
контекст поста:

.. code-block:: python

   await client.edit_comment(
       chat_id=-123456,
       post_id=987654,
       message_id=comment.id,
       text="Обновленный комментарий",
   )
   await client.add_comment_reaction(
       chat_id=-123456,
       post_id=987654,
       message_id=comment.id,
       reaction="👍",
   )
   await client.delete_comment(
       chat_id=-123456,
       post_id=987654,
       message_ids=[comment.id],
   )

``subscribe_comments(chat_id, post_id)`` подписывает клиента на события ветки.
Для отмены передайте ``subscribe=False``. Счетчики комментариев можно запросить
через ``get_comments_info(chat_id, post_ids)``; ``delete_user_comments()``
удаляет комментарии указанного автора в ветке поста.

Если у ``Message`` заполнены ``chat_id`` и ``post_id``, методы ``answer()``,
``reply()``, ``edit()``, ``delete()``, ``react()`` и ``unreact()`` используют
контекст комментария. Отправка и редактирование через эти методы сохраняют
контекст в возвращенном ``Message``. Если ``post_id`` не пришел в объекте,
используйте явные методы клиента с известным ID поста.

Отложенная отправка комментариев не поддерживается: ``send_comment()`` не
принимает ``send_at``, а ``Message.answer()`` и ``Message.reply()`` с
``post_id`` и ненулевым ``send_at`` вызывают ``ValueError``.

Справочник
-----------

:meth:`pymax.Client.send_comment`, :meth:`pymax.Client.fetch_comments`,
:meth:`pymax.Client.subscribe_comments`, :meth:`pymax.Client.get_comments_info`,
:meth:`pymax.Client.delete_user_comments` и другие :doc:`api/methods`.
Объект результата: :doc:`types/message`.
