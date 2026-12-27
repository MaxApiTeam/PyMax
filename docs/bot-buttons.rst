Inline-кнопки ботов
===================

Входящее сообщение с клавиатурой можно получить в обработчике
``on_message``. Функция ниже — фрагмент: вызовите ее с этим сообщением
и подключенным клиентом.

``InlineKeyboardAttachment.keyboard.buttons`` — список строк кнопок.
``callback_id`` находится во вложении клавиатуры, а тип и ``payload`` —
в конкретной кнопке. Для callback-кнопки можно передать их в
``client.send_callback()``:

.. code-block:: python

   from pymax import Client, Message
   from pymax.types import ButtonType, InlineKeyboardAttachment


   async def press_first_callback(message: Message, client: Client) -> None:
       for attach in message.attaches:
           if not isinstance(attach, InlineKeyboardAttachment):
               continue

           for row in attach.keyboard.buttons:
               for button in row:
                   if button.type == ButtonType.CALLBACK:
                       result = await client.send_callback(
                           callback_id=attach.callback_id,
                           type=button.type,
                           payload=button.payload,
                       )
                       print(result.success)
                       return

Результат — :doc:`types/callback_response`. Поля ``message`` и ``chat``
могут отсутствовать; если Max их вернул, у них доступны методы действий.

Справочник
-----------

:meth:`pymax.Client.send_callback`, :doc:`types/inline_keyboard_attachment`
и :doc:`types/callback_response`.
