Методы клиента по задачам
=========================

.. currentmodule:: pymax

Ссылки ведут к сигнатурам и параметрам :class:`Client`. Общие методы также
доступны у :class:`WebClient`; особенности транспорта описаны в :doc:`client`.

Подключение и события
---------------------

* :meth:`Client.connect`, :meth:`Client.start`, :meth:`Client.stop`,
  :meth:`Client.close`, :meth:`Client.relogin`.
* :meth:`Client.include_router`, :meth:`Client.add_middleware`.
* :meth:`Client.on_start`, :meth:`Client.on_error`, :meth:`Client.on_disconnect`.
* :meth:`Client.on_message`, :meth:`Client.on_message_edit`,
  :meth:`Client.on_message_delete`, :meth:`Client.on_message_read`.
* :meth:`Client.on_typing`, :meth:`Client.on_presence`,
  :meth:`Client.on_reaction_update`, :meth:`Client.on_chat_update`,
  :meth:`Client.on_story_update`, :meth:`Client.on_raw`.

Регистрация обработчиков и порядок вызовов: :doc:`/router`.
Запуск и завершение клиента: :doc:`/client-lifecycle`.

Сообщения и вложения
--------------------

* :meth:`Client.send_message`, :meth:`Client.forward_message`,
  :meth:`Client.edit_message`, :meth:`Client.delete_message`.
* :meth:`Client.get_message`, :meth:`Client.get_messages`,
  :meth:`Client.fetch_history`.
* :meth:`Client.pin_message`, :meth:`Client.read_message`, :meth:`Client.vote_poll`.
* :meth:`Client.add_reaction`, :meth:`Client.get_reactions`,
  :meth:`Client.remove_reaction`.
* :meth:`Client.get_video_by_id`, :meth:`Client.get_file_by_id`.

Примеры: :doc:`/messages`, :doc:`/files`.

Комментарии
-----------

* :meth:`Client.send_comment`, :meth:`Client.get_comment`,
  :meth:`Client.get_comments`, :meth:`Client.fetch_comments`.
* :meth:`Client.edit_comment`, :meth:`Client.delete_comment`,
  :meth:`Client.delete_user_comments`.
* :meth:`Client.add_comment_reaction`, :meth:`Client.remove_comment_reaction`.
* :meth:`Client.subscribe_comments`, :meth:`Client.get_comments_info`.
* :meth:`Client.set_channel_comments`, :meth:`Client.block_comment_author`.

Примеры и выбор идентификаторов: :doc:`/comments`.

Группы и каналы
---------------

* :meth:`Client.create_group`, :meth:`Client.get_chat`, :meth:`Client.get_chats`,
  :meth:`Client.fetch_chats`.
* :meth:`Client.join_group`, :meth:`Client.join_channel`,
  :meth:`Client.leave_group`, :meth:`Client.leave_channel`, :meth:`Client.delete_chat`.
* :meth:`Client.resolve_group_by_link`, :meth:`Client.rework_invite_link`.
* :meth:`Client.invite_users_to_group`, :meth:`Client.invite_users_to_channel`,
  :meth:`Client.remove_users_from_group`, :meth:`Client.get_chat_members`.
* :meth:`Client.change_group_settings`, :meth:`Client.change_group_profile`,
  :meth:`Client.add_admin`.
* :meth:`Client.get_join_requests`, :meth:`Client.confirm_join_request`,
  :meth:`Client.confirm_join_requests`, :meth:`Client.decline_join_request`,
  :meth:`Client.decline_join_requests`.

Примеры: :doc:`/chats`.

Пользователи и контакты
-----------------------

* :meth:`Client.get_user`, :meth:`Client.get_users`, :meth:`Client.fetch_users`,
  :meth:`Client.get_cached_user`.
* :meth:`Client.search_by_phone`, :meth:`Client.get_chat_id`.
* :meth:`Client.add_contact`, :meth:`Client.remove_contact`, :meth:`Client.import_contacts`.

Примеры: :doc:`/users`.

Профиль, папки и сессии
-----------------------

* :meth:`Client.change_profile`, :meth:`Client.request_profile_photo_upload_url`.
* :meth:`Client.change_profile_settings`, :meth:`Client.set_presence`.
* :meth:`Client.create_folder`, :meth:`Client.get_folders`,
  :meth:`Client.update_folder`, :meth:`Client.delete_folder`.
* :meth:`Client.get_sessions`, :meth:`Client.close_all_sessions`, :meth:`Client.logout`.

Примеры: :doc:`/account`.

Авторизация и 2FA
-----------------

* :meth:`Client.set_2fa`, :meth:`Client.check_2fa`, :meth:`Client.remove_2fa`,
  :meth:`Client.change_password`.
* :meth:`Client.authorize_qr_login`, :meth:`Client.is_update_available`.

Для :meth:`Client.authorize_qr_login` нужен TCP-клиент с ``ANDROID`` или ``IOS``.
Контракты auth-flow и провайдеров: :doc:`auth`.

Истории
-------

* :meth:`Client.send_story`, :meth:`Client.get_stories`, :meth:`Client.get_stories_feed`,
  :meth:`Client.get_stories_by_id`.
* :meth:`Client.edit_story`, :meth:`Client.delete_story`, :meth:`Client.read_story`.
* :meth:`Client.get_story_detailed_stats`, :meth:`Client.add_story_reaction`,
  :meth:`Client.remove_story_reaction`.

Примеры и ограничения: :doc:`/stories`.

Боты
----

* :meth:`Client.get_bot_init_data`, :meth:`Client.send_callback`.

Кнопки и callback-события: :doc:`/bot-buttons`.
