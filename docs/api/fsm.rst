FSM API
=======

Объявление состояний, полный пример диалога, порядок обработчиков и
ограничения TTL описаны в :doc:`/fsm`.

.. autoclass:: pymax.fsm.FSMContext

.. autoclass:: pymax.fsm.State
   :members: full_name
   :exclude-members: owner, name

.. autoclass:: pymax.fsm.FsmGroup

.. autoclass:: pymax.fsm.InMemoryFSM
   :members: get_state, set_state, get_data, set_data, update_data, clear
