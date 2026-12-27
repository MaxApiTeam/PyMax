from __future__ import annotations

import asyncio
import inspect
from contextlib import suppress
from enum import Enum, auto
from typing import TYPE_CHECKING, Any, Generic, TypeVar, get_type_hints

from pydantic import BaseModel

from pymax.di import DiContext, DiResolver
from pymax.filters import Filter
from pymax.logging import get_logger
from pymax.protocol import InboundFrame
from pymax.types import Chat, MessageDeleteEvent, StoryPreview
from pymax.types.domain import Message
from pymax.types.events import (
    MessageReadEvent,
    PresenceEvent,
    ReactionUpdateEvent,
    TypingEvent,
)

from .enums import EventType
from .mapping import DispatchEvent, EventMapper, EventResolver
from .middleware import Middleware, MiddlewareNext
from .router import (
    DisconnectCallback,
    DisconnectDecorator,
    ErrorContext,
    ErrorDecorator,
    ErrorEntry,
    ErrorScope,
    ErrorSource,
    HandlerCallback,
    HandlerDecorator,
    HandlerEntry,
    PropagationPolicy,
    Router,
    StartCallback,
    StartDecorator,
)

if TYPE_CHECKING:
    from collections.abc import Generator

    from pymax.app import App
    from pymax.base import BaseClient


logger = get_logger(__name__)

ClientT = TypeVar("ClientT", bound="BaseClient")
EventT = TypeVar("EventT", bound=BaseModel)


class Propagation(Enum):
    STOP = auto()
    CONTINUE = auto()


class CallResult(Enum):
    STOP = auto()
    CONTINUE = auto()
    NOT_MATCHED = auto()
    OTHER = auto()  # TODO: remove maybe? just use stop, idk


class Dispatcher(Generic[ClientT]):
    def __init__(self, app: App[ClientT], root_router: Router[ClientT] | None = None) -> None:
        self.root_router: Router[ClientT] = root_router or Router()
        self.middlewares: list[Middleware[ClientT]] = self.root_router.middlewares
        self.internal_router: Router[ClientT] = Router()
        self.resolver = EventResolver()
        self.mapper = EventMapper(app)
        self.startup_tasks: list[asyncio.Task[Any]] = []
        self.client: ClientT | None = None
        self.app = app
        self.di_resolver = DiResolver()

    def bind_client(self, client: ClientT) -> None:
        self.client = client

    def include_router(self, router: Router[ClientT]) -> None:
        self.root_router.include_router(router)
        logger.debug(
            "router included handlers=%s children=%s",
            len(router.handlers),
            len(router.children),
        )

    def add_middleware(self, middleware: Middleware) -> None:
        if middleware not in self.middlewares:  # TODO: make better comparison or just remove it
            self.middlewares.append(middleware)
        else:
            logger.warning(f"Middleware {middleware.__class__.__name__} is already registered")

    def on_internal(
        self,
        event: EventType,
        *filters: Filter[Any, ClientT],
    ) -> HandlerDecorator[Any, ClientT]:
        logger.debug(
            "registering internal handler event=%s filters=%s",
            event,
            len(filters),
        )
        return self.internal_router.on(event, *filters)

    def on(
        self,
        event: EventType,
        *filters: Filter[Any, ClientT],
    ) -> HandlerDecorator[Any, ClientT]:
        logger.debug("registering handler event=%s filters=%s", event, len(filters))
        return self.root_router.on(event, *filters)

    def on_error(self, scope: ErrorScope = ErrorScope.GLOBAL) -> ErrorDecorator[ClientT]:
        return self.root_router.on_error(scope)

    def on_disconnect(self) -> DisconnectDecorator:
        """Регистрирует обработчик сетевого отключения на root router."""
        return self.root_router.on_disconnect()

    def on_message(
        self,
        *filters: Filter[Message, ClientT],
    ) -> HandlerDecorator[Message, ClientT]:
        logger.debug("registering message handler filters=%s", len(filters))
        return self.root_router.on_message(*filters)

    def on_message_edit(
        self,
        *filters: Filter[Message, ClientT],
    ) -> HandlerDecorator[Message, ClientT]:
        logger.debug("registering message edit handler filters=%s", len(filters))
        return self.root_router.on_message_edit(*filters)

    def on_message_delete(
        self,
        *filters: Filter[MessageDeleteEvent, ClientT],
    ) -> HandlerDecorator[MessageDeleteEvent, ClientT]:
        return self.root_router.on_message_delete(*filters)

    def on_message_read(
        self,
        *filters: Filter[MessageReadEvent, ClientT],
    ) -> HandlerDecorator[MessageReadEvent, ClientT]:
        return self.root_router.on_message_read(*filters)

    def on_typing(
        self,
        *filters: Filter[TypingEvent, ClientT],
    ) -> HandlerDecorator[TypingEvent, ClientT]:
        return self.root_router.on_typing(*filters)

    def on_presence(
        self,
        *filters: Filter[PresenceEvent, ClientT],
    ) -> HandlerDecorator[PresenceEvent, ClientT]:
        return self.root_router.on_presence(*filters)

    def on_reaction_update(
        self,
        *filters: Filter[ReactionUpdateEvent, ClientT],
    ) -> HandlerDecorator[ReactionUpdateEvent, ClientT]:
        return self.root_router.on_reaction_update(*filters)

    def on_chat_update(
        self,
        *filters: Filter[Chat, ClientT],
    ) -> HandlerDecorator[Chat, ClientT]:
        return self.root_router.on_chat_update(*filters)

    def on_story_update(
        self,
        *filters: Filter[StoryPreview, ClientT],
    ) -> HandlerDecorator[StoryPreview, ClientT]:
        return self.root_router.on_story_update(*filters)

    def on_raw(
        self,
        *filters: Filter[InboundFrame, ClientT],
    ) -> HandlerDecorator[InboundFrame, ClientT]:
        return self.root_router.on_raw(*filters)

    def on_start(self) -> StartDecorator[ClientT]:
        return self.root_router.on_start()

    def iter_routers(self) -> Generator[Router[ClientT], Any, None]:
        yield from self._iter_router(self.root_router)

    def _iter_router(self, router: Router[ClientT]) -> Generator[Router[ClientT], Any, None]:
        yield router

        for child in router.children:
            yield from self._iter_router(child)

    def iter_error_entries(
        self,
    ) -> Generator[tuple[Router[ClientT], ErrorEntry[ClientT]], Any, None]:
        for router in self.iter_routers():
            for entry in router.error_handlers:
                yield router, entry

    def iter_disconnect_handlers(self) -> Generator[DisconnectCallback, Any, None]:
        """Итерирует обработчики disconnect по root router и его детям."""
        for router in self.iter_routers():
            yield from router.disconnect_handlers

    def iter_error_handlers(
        self,
        failed_router: Router[ClientT],
    ) -> Generator[ErrorEntry[ClientT], Any, None]:
        for owner_router, entry in self.iter_error_entries():
            if entry.scope is ErrorScope.LOCAL and owner_router is not failed_router:
                continue

            yield entry

    async def emit_start(self, client: ClientT) -> None:
        tasks: list[asyncio.Task[Any]] = []

        for router in self.iter_routers():  # TODO: create iter_on_start_handlers
            for handler in router.on_start_handlers:
                task = asyncio.create_task(self._run_start_handler(router, handler, client))
                task.add_done_callback(_log_task_error)
                tasks.append(task)

        self.startup_tasks.extend(tasks)

    async def _run_start_handler(
        self,
        router: Router[ClientT],
        handler: StartCallback[ClientT],
        client: ClientT,
    ) -> None:
        try:
            result = handler(client)

            if inspect.isawaitable(result):
                await result

        except Exception as e:
            handled = await self.emit_error(
                e,
                EventType.ON_START,
                None,
                router,
                handler,
            )

            if not handled:
                raise

    async def stop_startup_tasks(self) -> None:
        if not self.startup_tasks:
            return

        for task in self.startup_tasks:
            if not task.done():
                task.cancel()

        for task in self.startup_tasks:
            with suppress(asyncio.CancelledError, Exception):
                await task

        self.startup_tasks = []

    async def dispatch(self, frame: InboundFrame) -> None:
        try:
            event_type = self.resolver.resolve(frame)

            if event_type is not None:
                logger.debug("dispatching event type=%s", event_type)
                event = self.mapper.map(event_type, frame)

                if event:
                    await self._dispatch_to_router(
                        self.internal_router,
                        event_type,
                        event,
                        apply_middleware=False,
                    )
                    if self.client:
                        async with self.app.fsm_storage.isolate(self.client, event):
                            await self._dispatch_to_router(self.root_router, event_type, event)
                    else:
                        await self._dispatch_to_router(self.root_router, event_type, event)
            else:
                logger.debug(
                    "dispatching raw event only opcode=%s cmd=%s",
                    frame.opcode,
                    frame.cmd,
                )
        finally:
            await self._dispatch_to_router(self.root_router, EventType.RAW, frame)

    async def _dispatch_to_router(
        self,
        router: Router[ClientT],
        event_type: EventType,
        event: DispatchEvent,
        *,
        apply_middleware: bool = True,
    ) -> None:
        router_filter: Filter[Any, ClientT] | None = None
        if event_type in (EventType.MESSAGE_NEW, EventType.MESSAGE_EDIT):
            router_filter = router.message_filter
        elif event_type is EventType.CHAT_UPDATE:
            router_filter = router.chat_filter

        if router_filter is not None:
            try:
                if not await self._match_filter(router_filter, event):
                    return
            except Exception as e:
                if not await self.emit_error(e, event_type, event, router, None):
                    raise
                return

        for entry in router.handlers.get(event_type, []):
            try:
                result = await self._dispatch_to_entry(entry, event, event_type, apply_middleware)

                if result is CallResult.STOP or (
                    router.propagation is PropagationPolicy.FIRST_MATCH
                    and result is CallResult.OTHER
                ):
                    break

            except Exception as e:
                handled = await self.emit_error(e, event_type, event, router, entry)
                if not handled:
                    raise

        for child in router.children:
            await self._dispatch_to_router(
                child,
                event_type,
                event,
                apply_middleware=apply_middleware,
            )

    async def _dispatch_to_entry(
        self,
        entry: HandlerEntry[Any, ClientT],
        event: DispatchEvent,
        event_type: EventType,
        apply_middleware: bool = True,
    ) -> CallResult:
        if await self._matches(entry, event):
            logger.debug(
                "calling handler event=%s callback=%s",
                event_type,
                _callback_name(entry.callback),
            )
            if apply_middleware:
                result = await self._call_with_middleware(entry.callback, event)
            else:
                result = await self._call(entry.callback, event)
            match result:
                case Propagation.STOP:
                    return CallResult.STOP
                case Propagation.CONTINUE:
                    return CallResult.CONTINUE
                case _:
                    return CallResult.OTHER

        return CallResult.NOT_MATCHED

    async def _call_with_middleware(
        self,
        callback: HandlerCallback[DispatchEvent, ClientT],
        event: DispatchEvent,
    ) -> Any:

        async def call_handler(event: DispatchEvent) -> Any:
            return await self._call(callback, event)

        call_next: MiddlewareNext = call_handler

        for middleware in reversed(self.middlewares):
            next_ = call_next

            async def wrapped(
                event: DispatchEvent,
                middleware: Middleware[ClientT] = middleware,
                next_: MiddlewareNext = next_,
            ) -> Any:
                if self.client is None:
                    raise RuntimeError("client is not bound")

                return await middleware(
                    self.client,
                    event,
                    next_,
                )

            call_next = wrapped

        return await call_next(event)

    async def _match_filter(
        self, filter: Filter[Any, ClientT], event: DispatchEvent
    ) -> bool:  # TODO: filter annotation
        if not self.client:
            return False
        filter_match = filter(event, self.client)
        return await filter.resolve_filter_result(filter_match)

    async def _matches(
        self,
        entry: HandlerEntry[DispatchEvent, ClientT],
        event: DispatchEvent,
    ) -> bool:
        for flt in entry.filters:
            result = await self._match_filter(flt, event)
            if not result:
                logger.debug(
                    "handler skipped by filter callback=%s",
                    _callback_name(entry.callback),
                )
                return False
        return True

    async def _call(
        self, callback: HandlerCallback[DispatchEvent, ClientT], event: DispatchEvent
    ) -> Any:
        if self.client is None:
            raise RuntimeError("client is not bound")

        signature = inspect.signature(callback)
        bound = signature.bind_partial(event, self.client)
        bound.apply_defaults()

        missing_parameters = [
            (name, parameter)
            for name, parameter in signature.parameters.items()
            if name not in bound.arguments
        ]

        if missing_parameters:
            hints = get_type_hints(callback, include_extras=True)

            for name, parameter in missing_parameters:
                annotation = hints.get(name, parameter.annotation)

                ctx = DiContext(self.app, event, self.client)
                result = await self.di_resolver.resolve(annotation, ctx)

                if result is None:
                    raise ValueError(f"No resolver was found for parameter: `{parameter}`")

                bound.arguments[name] = result

        result = callback(*bound.args, **bound.kwargs)

        if inspect.isawaitable(result):
            return await result

        return result

    async def emit_error(
        self,
        exception: Exception,
        event_type: EventType,
        event: Any,
        router: Router[ClientT],
        handler: ErrorSource[ClientT] | None,
    ) -> bool:
        client = self.client
        handled = False

        if client is None:
            raise RuntimeError("client is not bound to dispatcher")

        ctx = ErrorContext[ClientT](
            client=client,
            event_type=event_type,
            event=event,
            router=router,
            handler=handler,
        )
        for entry in self.iter_error_handlers(router):
            handled = True
            try:
                result = entry.callback(exception, ctx)

                if inspect.isawaitable(result):
                    await result
            except Exception as e:
                logger.exception("Error while error handling: %s", e)
                return False

        return handled

    async def emit_disconnect(
        self,
        exception: Exception,
        reconnect: bool,
        delay: float,
    ) -> None:
        """Вызывает обработчики потери соединения.

        Ошибки внутри disconnect-handler-ов логируются и не прерывают reconnect.
        """

        if self.client is None:
            raise RuntimeError("client is not bound to dispatcher")

        for handler in self.iter_disconnect_handlers():
            try:
                result = handler(exception, reconnect, delay)

                if inspect.isawaitable(result):
                    await result
            except Exception as e:
                logger.exception("Error during disconnect handling: %s", e)


def _callback_name(callback: Any) -> str:
    return getattr(
        callback,
        "__qualname__",
        getattr(callback, "__name__", repr(callback)),
    )


def _log_task_error(task: asyncio.Task[Any]) -> None:
    try:
        task.result()
    except asyncio.CancelledError:
        pass
    except Exception:
        logger.exception("startup task failed")
