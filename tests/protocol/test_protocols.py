from __future__ import annotations

import msgpack
import pytest
import zstandard

from pymax.api.messages.enums import ItemType
from pymax.protocol import Command, InboundFrame, Opcode, OutboundFrame
from pymax.protocol.tcp.compression import Lz4BlockCompression, ZstdCompression
from pymax.protocol.tcp.framing import TcpPacketFramer
from pymax.protocol.tcp.payload import MsgpackPayloadCodec, TcpPayloadDecoder
from pymax.protocol.tcp.protocol import TcpProtocol
from pymax.protocol.ws.protocol import WsProtocol


def test_websocket_protocol_roundtrip_and_invalid_frames() -> None:
    protocol = WsProtocol()
    outbound = OutboundFrame(
        ver=protocol.version,
        opcode=Opcode.PING,
        cmd=Command.REQUEST,
        seq=7,
        payload={"interactive": True},
    )

    encoded = protocol.encode(outbound)
    decoded = protocol.decode(encoded)

    assert decoded.opcode == Opcode.PING
    assert decoded.payload == {"interactive": True}
    assert protocol.decode("{").opcode == 0
    assert protocol.decode('{"opcode": "bad"}').payload is None


def test_tcp_protocol_roundtrip() -> None:
    protocol = TcpProtocol()
    outbound = OutboundFrame(
        ver=protocol.version,
        opcode=Opcode.CHAT_HISTORY,
        cmd=Command.REQUEST,
        seq=3,
        payload={"chatId": 100, "itemType": ItemType.REGULAR},
    )

    decoded = protocol.decode(protocol.encode(outbound))

    assert decoded == InboundFrame(
        opcode=Opcode.CHAT_HISTORY,
        cmd=Command.REQUEST,
        seq=3,
        payload={"chatId": 100, "itemType": ItemType.REGULAR.value},
        raw={"chatId": 100, "itemType": ItemType.REGULAR.value},
    )


def test_tcp_protocol_supports_two_byte_sequence_ids() -> None:
    protocol = TcpProtocol()
    outbound = OutboundFrame(
        ver=protocol.version,
        opcode=Opcode.PING,
        cmd=Command.REQUEST,
        seq=0xFFFF,
        payload={"interactive": True},
    )

    decoded = protocol.decode(protocol.encode(outbound))

    assert decoded.seq == 0xFFFF
    assert decoded.opcode == Opcode.PING


def test_tcp_framer_uses_expected_header_layout() -> None:
    framer = TcpPacketFramer()
    packed = framer.pack(
        ver=10,
        cmd=Command.RESPONSE,
        seq=0x0100,
        opcode=Opcode.PING,
        flags=2,
        payload_bytes=b"abc",
    )

    assert framer.HEADER_SIZE == 10
    assert packed[: framer.HEADER_SIZE] == bytes(
        [0x0A, 0x01, 0x01, 0x00, 0x00, 0x01, 0x02, 0x00, 0x00, 0x03]
    )


def test_tcp_framer_handles_short_and_incomplete_packets() -> None:
    framer = TcpPacketFramer()
    packed = framer.pack(
        ver=10,
        cmd=Command.RESPONSE,
        seq=1,
        opcode=Opcode.PING,
        flags=2,
        payload_bytes=b"abc",
    )

    packet = framer.unpack(packed)

    assert framer.unpack(b"short") is None
    assert framer.unpack(packed[:-1]) is None
    assert framer.unpack_header(b"short") is None
    assert framer.unpack_header(packed[: framer.HEADER_SIZE]) == 3
    assert packet is not None
    assert packet.header.cmd == Command.RESPONSE
    assert packet.header.flags == 2
    assert packet.payload_bytes == b"abc"


def test_msgpack_codec_serializes_enums_and_decoder_normalizes_keys() -> None:
    codec = MsgpackPayloadCodec()
    encoded = codec.encode({1: {b"name": ItemType.DELAYED}, "list": [ItemType.REGULAR]})
    decoded = TcpPayloadDecoder(serializer=codec).decode(encoded)

    assert decoded == {
        "1": {"name": ItemType.DELAYED.value},
        "list": [ItemType.REGULAR.value],
    }


def test_tcp_payload_accepts_nil_but_rejects_non_mapping_values() -> None:
    decoder = TcpPayloadDecoder(serializer=MsgpackPayloadCodec())
    assert decoder.decode(msgpack.packb(None)) is None
    with pytest.raises(ValueError, match="MessagePack mapping"):
        decoder.decode(msgpack.packb([1, 2]))


def test_msgpack_codec_uses_first_dict_when_stream_has_extra_data() -> None:
    codec = MsgpackPayloadCodec()
    encoded = msgpack.packb({"ok": True}, use_bin_type=True) + msgpack.packb(
        ["ignored"], use_bin_type=True
    )

    assert codec.decode(encoded) == {"ok": True}


def test_msgpack_codec_decodes_wrapped_value_extension() -> None:
    codec = MsgpackPayloadCodec()
    expected = {
        "expiresAt": 1783264954296,
        "pollingInterval": 5000,
        "ttl": 119992,
    }
    encoded = msgpack.packb(
        {key: msgpack.ExtType(1, msgpack.packb(value)) for key, value in expected.items()},
        use_bin_type=True,
    )

    assert codec.decode(encoded) == expected


def test_tcp_payload_decoder_preserves_unknown_extensions() -> None:
    codec = MsgpackPayloadCodec()
    extension = msgpack.ExtType(42, b"unknown")
    decoder = TcpPayloadDecoder(serializer=codec)

    decoded = decoder.decode(msgpack.packb({"extension": extension}, use_bin_type=True))

    assert decoded["extension"] == extension
    assert isinstance(decoded["extension"], msgpack.ExtType)


@pytest.mark.parametrize("flags", [4, 0x80, 0xFE])
def test_tcp_payload_decoder_decompresses_lz4_for_compression_factor(flags: int) -> None:
    # This is a raw LZ4 block produced by the official-compatible compressor.
    # Its first byte is 0xF4, which MsgPack reads as -12 when decompression is
    # incorrectly skipped for cof=4.
    compressed = bytes.fromhex(
        "f40a84a6707265666978a27878a464617461b0664a73436c4b437508008f"
        "a47461696cd92a79010016dfa6726570656174d9684142434404004c5044"
        "41424344"
    )
    decoder = TcpPayloadDecoder(
        serializer=MsgpackPayloadCodec(),
        compression=Lz4BlockCompression(),
    )

    decoded = decoder.decode(compressed, flags=flags)

    assert decoded == {
        "prefix": "xx",
        "data": "fJsClKCufJsClKCu",
        "tail": "y" * 42,
        "repeat": "ABCD" * 26,
    }


@pytest.mark.parametrize("payload_size", [5_242_879, 5_242_880, 5_242_881])
def test_tcp_protocol_decompresses_lz4_at_five_megabyte_boundary(payload_size: int) -> None:
    # This map's MessagePack envelope occupies 11 bytes with a bin32 value.
    expected = {"data": b"x" * (payload_size - 11)}
    payload_bytes = msgpack.packb(expected, use_bin_type=True)
    assert len(payload_bytes) == payload_size

    # A raw LZ4 block containing one literal sequence and no matches.
    extra_length = len(payload_bytes) - 15
    compressed = (
        b"\xf0" + b"\xff" * (extra_length // 255) + bytes([extra_length % 255]) + payload_bytes
    )
    protocol = TcpProtocol()
    packet = protocol.framer.pack(
        ver=10,
        cmd=Command.RESPONSE,
        seq=1,
        opcode=Opcode.CHAT_HISTORY,
        flags=1,
        payload_bytes=compressed,
    )

    assert protocol.decode(packet).payload == expected


def test_tcp_payload_decoder_rejects_lz4_exceeding_compression_factor_bound() -> None:
    # 19 compressed bytes expand to a 108-byte MessagePack map: {"data": "x" * 100}.
    compressed = bytes.fromhex("9f81a464617461d9647801004b507878787878")
    decoder = TcpPayloadDecoder(
        serializer=MsgpackPayloadCodec(),
        compression=Lz4BlockCompression(),
    )

    assert decoder.decode(compressed, flags=6) == {"data": "x" * 100}
    with pytest.raises(ValueError, match="LZ4: output too large"):
        decoder.decode(compressed, flags=5)


def test_tcp_payload_decoder_caps_lz4_output_even_with_high_factor() -> None:
    # One literal and one match expanding to 64 MiB + 1. Padding with a final
    # literal sequence keeps the declared factor high enough for this block.
    extra = 64 * 1024 * 1024 - 19
    compressed = (
        b"\x1fx\x01\x00"
        + b"\xff" * (extra // 255)
        + bytes([extra % 255])
        + b"\xf0"
        + b"\xff" * 10
        + b"\x00"
        + b"x" * 2565
    )
    assert len(compressed) * 0xFE > 64 * 1024 * 1024 + 2566
    decoder = TcpPayloadDecoder(
        serializer=MsgpackPayloadCodec(),
        compression=Lz4BlockCompression(),
    )
    with pytest.raises(ValueError, match="LZ4: output too large"):
        decoder.decode(compressed, flags=0xFE)


def test_tcp_payload_decoder_decompresses_zstd() -> None:
    expected = {"error": "FAIL_LOGIN_TOKEN", "message": "Token expired"}
    compressed = zstandard.ZstdCompressor().compress(msgpack.packb(expected, use_bin_type=True))
    decoder = TcpPayloadDecoder(
        serializer=MsgpackPayloadCodec(),
        compression=Lz4BlockCompression(),
        zstd_compression=ZstdCompression(),
    )

    assert decoder.decode(compressed, flags=0xFF) == expected


def test_zstd_decompression_rejects_oversized_output() -> None:
    compressed = zstandard.ZstdCompressor().compress(b"x" * 128)

    with pytest.raises(ValueError, match="output too large"):
        ZstdCompression().decompress(compressed, max_output=64)


def test_lz4_decompresses_literals_and_rejects_invalid_blocks() -> None:
    compression = Lz4BlockCompression()

    assert compression.decompress(bytes([0x50]) + b"hello") == b"hello"

    with pytest.raises(ValueError, match="zero offset"):
        compression.decompress(bytes([0x01, 0x00, 0x00]))


@pytest.mark.parametrize(
    ("compressed", "expected"),
    [
        (b"\x50hello", b"hello"),
        (b"\x14a\x01\x00\x50aaaaa", b"a" * 14),
    ],
)
def test_lz4_enforces_output_limit(compressed: bytes, expected: bytes) -> None:
    compression = Lz4BlockCompression()

    assert compression.decompress(compressed, max_output=len(expected)) == expected
    with pytest.raises(ValueError, match="LZ4: output too large"):
        compression.decompress(compressed, max_output=len(expected) - 1)
