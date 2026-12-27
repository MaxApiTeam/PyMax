Filters API
===========

Примеры регистрации, сочетания фильтров и собственного ``Filter``:
:doc:`/filters`. Готовые фильтры ``Command``, ``Reply``, ``Forwarded``,
``FromMe`` и ``HasAttachment`` описаны в :doc:`router`.

Точки входа
-----------

``from pymax.filters import F`` дает готовый экземпляр ``MagicFilter``.
``F.message`` проверяет события ``Message``, ``F.chat`` — события ``Chat``.
Каждый контейнер предоставляет только перечисленные ниже поля.

.. autoclass:: pymax.filters.MagicFilter
   :members: message, chat
   :undoc-members:

Поля сообщения
--------------

Контейнер возвращается из ``F.message``, а также из ``F.chat.last_message``
и ``F.chat.pinned_message``. Во вложенном контейнере поля относятся к сообщению
внутри события ``Chat``.

.. autoclass:: pymax.filters.containers.MessageContainer
   :members:
   :undoc-members:

Поля чата
---------

.. autoclass:: pymax.filters.containers.ChatContainer
   :members:
   :undoc-members:

Операции над полем
------------------

Ссылки на поля создаются контейнерами. Обычно создавать ``FieldRef`` вручную
не нужно. Тип ссылки определяет доступные операции:

* Любой ``FieldRef``: ``==``, ``!=``, ``is_none()`` и ``is_empty()``.
  Ссылка без сравнения, например ``F.message.attaches``, проверяет
  ``bool(value)``. ``is_none()`` проверяет именно ``None``, а ``is_empty()``
  сравнивает значение с пустым списком ``[]``.
* ``TextFieldRef`` добавляет ``contains()``, ``startswith()`` и ``endswith()``.
  Они работают со строками; ``ignore_case=True`` сравнивает строки через
  ``casefold()``.
* ``NumberFieldRef`` добавляет ``<``, ``<=``, ``>`` и ``>=``, а также
  ``between(minimum, maximum)`` с включенными границами. Эти операции принимают
  значения ``int`` и ``float``, кроме ``bool``.

Операции над полем возвращают фильтр, который можно объединять с другими
через ``&``, ``|`` и ``~``. Для неподходящего типа события или отсутствующего
поля проверка поля возвращает ``False``. Отрицание ``~`` инвертирует уже
полученный результат.

.. autoclass:: pymax.filters.base.FieldRef
   :members: is_none, is_empty
   :undoc-members:

.. autoclass:: pymax.filters.refs.TextFieldRef
   :members: contains, startswith, endswith
   :undoc-members:

.. autoclass:: pymax.filters.refs.NumberFieldRef
   :members: between
   :undoc-members:
