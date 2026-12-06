import asyncio
import io
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageSequence

from core.globals import ROOT

FONTS_DIR = ROOT / "src" / "website" / "static" / "fonts"
CAPTION_FONTS = (FONTS_DIR / "OPTIFutura-ExtraBlackCond.otf", FONTS_DIR / "Segoe UI Black.ttf")

STICKER_SIZE = 320
STICKER_MAX_BYTES = 512 * 1024
EMOJI_SIZE = 128
EMOJI_MAX_BYTES = 256 * 1024

DEFAULT_DURATION = 100
MAX_SIDE = 1024


class ImageError(Exception):
    pass


def _open(data: bytes) -> Image.Image:
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except Exception as exc:
        raise ImageError("that file is not an image i can read") from exc
    return image


def _frames(image: Image.Image) -> tuple[list[Image.Image], list[int]]:
    frames, durations = [], []
    for frame in ImageSequence.Iterator(image):
        frame = frame.convert("RGBA")
        frame.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        frames.append(frame)
        durations.append(frame.info.get("duration") or DEFAULT_DURATION)
    return frames, durations


def _encode_gif(frames: list[Image.Image], durations: list[int]) -> bytes:
    out = io.BytesIO()
    frames[0].save(
        out,
        format="GIF",
        save_all=len(frames) > 1,
        append_images=frames[1:],
        duration=durations if len(frames) > 1 else durations[0],
        loop=0,
        disposal=2,
        optimize=True,
    )
    return out.getvalue()


def _encode_png(frame: Image.Image) -> bytes:
    out = io.BytesIO()
    frame.save(out, format="PNG", optimize=True)
    return out.getvalue()


def _caption_font(size: int) -> ImageFont.FreeTypeFont:
    for path in CAPTION_FONTS:
        if Path(path).exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size)


def _wrap(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines = []
    for paragraph in text.splitlines() or [""]:
        words = paragraph.split()
        line = ""
        for word in words:
            attempt = f"{line} {word}".strip()
            if font.getlength(attempt) <= max_width or not line:
                line = attempt
            else:
                lines.append(line)
                line = word
        lines.append(line)
    # hard break single words that still overflow
    wrapped = []
    for line in lines:
        if font.getlength(line) <= max_width:
            wrapped.append(line)
            continue
        chars = max(1, int(len(line) * max_width / font.getlength(line)))
        wrapped.extend(textwrap.wrap(line, chars, break_long_words=True))
    return wrapped


def _caption_bar(text: str, width: int) -> Image.Image:
    size = max(1, width // 10)
    padding = width // 25
    font = _caption_font(size)
    lines = _wrap(text, font, width - padding * 2)

    ascent, descent = font.getmetrics()
    line_height = ascent + descent
    text_height = line_height * len(lines)
    bar = Image.new("RGBA", (width, text_height + size), "white")
    draw = ImageDraw.Draw(bar)
    y = size // 2
    for line in lines:
        draw.text((width / 2, y), line, font=font, fill="black", anchor="ma")
        y += line_height
    return bar


def _fit_square(frame: Image.Image, size: int) -> Image.Image:
    frame = frame.copy()
    frame.thumbnail((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(frame, ((size - frame.width) // 2, (size - frame.height) // 2))
    return canvas


def _shrink_to_limit(
    frames: list[Image.Image],
    durations: list[int],
    size: int,
    max_bytes: int,
) -> tuple[bytes, str]:
    animated = len(frames) > 1
    current = size
    while current >= 32:
        fitted = [_fit_square(_fit_square(frame, current), size) for frame in frames]
        data = _encode_gif(fitted, durations) if animated else _encode_png(fitted[0])
        if len(data) <= max_bytes:
            return data, "gif" if animated else "png"
        if animated and len(frames) > 2:
            durations = [a + b for a, b in zip(durations[::2], durations[1::2] + [0])]
            frames = frames[::2]
            continue
        current = int(current * 0.8)
    raise ImageError("could not get that image under the size limit")


def _to_gif(data: bytes) -> bytes:
    return _encode_gif(*_frames(_open(data)))


def _caption(data: bytes, text: str) -> tuple[bytes, str]:
    image = _open(data)
    frames, durations = _frames(image)
    bar = _caption_bar(text, frames[0].width)
    captioned = []
    for frame in frames:
        canvas = Image.new("RGBA", (frame.width, frame.height + bar.height), "white")
        canvas.paste(bar, (0, 0))
        canvas.paste(frame, (0, bar.height), frame)
        captioned.append(canvas)
    if len(captioned) > 1:
        return _encode_gif(captioned, durations), "gif"
    return _encode_png(captioned[0]), "png"


def _sticker(data: bytes) -> tuple[bytes, str]:
    return _shrink_to_limit(*_frames(_open(data)), STICKER_SIZE, STICKER_MAX_BYTES)


def _emoji(data: bytes) -> tuple[bytes, str]:
    return _shrink_to_limit(*_frames(_open(data)), EMOJI_SIZE, EMOJI_MAX_BYTES)


async def to_gif(data: bytes) -> bytes:
    return await asyncio.to_thread(_to_gif, data)


async def caption(data: bytes, text: str) -> tuple[bytes, str]:
    return await asyncio.to_thread(_caption, data, text)


async def to_sticker(data: bytes) -> tuple[bytes, str]:
    return await asyncio.to_thread(_sticker, data)


async def to_emoji(data: bytes) -> tuple[bytes, str]:
    return await asyncio.to_thread(_emoji, data)
