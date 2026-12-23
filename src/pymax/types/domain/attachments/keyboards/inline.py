from typing import Annotated, Any, Literal, TypeAlias

from pydantic import Field, model_validator

from pymax.types.domain.attachments import AttachmentType
from pymax.types.domain.base import CamelModel

from .enums import ButtonType


class BaseButton(CamelModel):
    text: str


class CallbackButton(BaseButton):
    type: Literal[ButtonType.CALLBACK] = ButtonType.CALLBACK
    text: str
    payload: str
    intent: str | None = None


class LinkButton(BaseButton):
    type: Literal[ButtonType.LINK] = ButtonType.LINK
    url: str


class ChatButton(BaseButton):
    type: Literal[ButtonType.CHAT] = ButtonType.CHAT
    payload: str


class GeoLocationButton(BaseButton):
    type: Literal[ButtonType.REQUEST_GEO_LOCATION] = ButtonType.REQUEST_GEO_LOCATION
    quick: bool | None = None


class RequestContactButton(BaseButton):
    type: Literal[ButtonType.REQUEST_CONTACT] = ButtonType.REQUEST_CONTACT


class OpenAppButton(BaseButton):
    type: Literal[ButtonType.OPEN_APP] = ButtonType.OPEN_APP
    contact_id: int | None = None
    payload: str | None = None
    web_app: str | None = None


class MessageButton(BaseButton):
    type: Literal[ButtonType.MESSAGE] = ButtonType.MESSAGE


class ClipboardButton(BaseButton):
    type: Literal[ButtonType.CLIPBOARD] = ButtonType.CLIPBOARD
    payload: str


class UnknownButton(CamelModel):
    """Неизвестный тип кнопки inline-клавиатуры.

    Max может присылать новые типы кнопок, которых ещё нет в модели. Чтобы
    такое сообщение в ``lastMessage`` любого чата не ломало разбор всего
    ``LoginResponse`` (и не блокировало вход аккаунта), неизвестная кнопка
    сохраняется как ``UnknownButton`` с исходными полями.
    """

    type: str

    @model_validator(mode="before")
    @classmethod
    def reject_known_button_type(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value

        button_type = value.get("type")
        if button_type in {b.value for b in ButtonType}:
            raise ValueError("Known button type should be parsed by its own model")

        return value


KnownButton: TypeAlias = Annotated[
    CallbackButton
    | ChatButton
    | LinkButton
    | RequestContactButton
    | GeoLocationButton
    | OpenAppButton
    | MessageButton
    | ClipboardButton,
    Field(discriminator="type"),
]
Button: TypeAlias = KnownButton | UnknownButton
ButtonRow: TypeAlias = list[Button]


class InlineKeyboard(CamelModel):
    """Inline-клавиатура со списком строк кнопок в ``buttons``."""

    buttons: list[ButtonRow]


class InlineKeyboardAttachment(CamelModel):
    """Вложение inline-клавиатуры.

    :ivar type: Тип вложения.
    :vartype type: Literal[AttachmentType.INLINE_KEYBOARD]
    :ivar keyboard: Данные inline-клавиатуры.
    :vartype keyboard: InlineKeyboard
    :ivar callback_id: ID клавиатуры для ``client.send_callback()``.
    :vartype callback_id: str
    """

    type: Literal[AttachmentType.INLINE_KEYBOARD] = Field(alias="_type")
    keyboard: InlineKeyboard
    callback_id: str
