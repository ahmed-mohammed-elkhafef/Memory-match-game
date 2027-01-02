"""Load, resize and cache every image the interface draws.

The manager owns all Pillow work so screens only ever ask for a ready
PhotoImage. Missing or broken files never raise: a drawn placeholder is used
instead and the problem is recorded in ``warnings``.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageTk

from memory_match import config
from memory_match.interfaces import theme


BACKGROUND_FILES = {
    "main_menu": "images/backgrounds/main_menu.png",
    "gameplay": "images/backgrounds/gameplay.png",
}

ICON_FILES = {
    "play": "images/icons/play.png",
    "trophy": "images/icons/trophy.png",
    "settings": "images/icons/settings.png",
    "help": "images/icons/help.png",
    "exit": "images/icons/exit.png",
    "back": "images/icons/back.png",
    "home": "images/icons/home.png",
    "restart": "images/icons/restart.png",
    "clock": "images/icons/clock.png",
    "target": "images/icons/target.png",
    "streak": "images/icons/streak.png",
    "music_on": "images/icons/music_on.png",
    "music_off": "images/icons/music_off.png",
    "sound_on": "images/icons/sound_on.png",
    "sound_off": "images/icons/sound_off.png",
}

CARD_BACK_FILE = "images/card_back.png"
LOGO_FILE = "images/logo.png"


class AssetManager:
    """Turn files on disk into cached PhotoImage objects of any size."""

    def __init__(
        self,
        assets_directory: Path | None = None,
        cards_directory: Path | None = None,
        scrim_top: int = 96,
        scrim_bottom: int = 196,
    ) -> None:
        """Remember where the artwork lives and prepare empty caches."""
        self.assets_directory = Path(assets_directory or theme.ASSETS_DIRECTORY)
        self.cards_directory = Path(cards_directory or config.CARD_IMAGES_DIRECTORY)
        self.scrim_top = scrim_top
        self.scrim_bottom = scrim_bottom
        self.warnings: list[str] = []
        self._missing: set[Path] = set()
        self._pil_cache: dict[object, Image.Image] = {}
        self._photo_cache: dict[object, ImageTk.PhotoImage] = {}
        self._fallback_font: ImageFont.FreeTypeFont | ImageFont.ImageFont | None = None

    # -- file access ---------------------------------------------------------

    def path_for(self, relative: str) -> Path:
        """Return the absolute path of an asset inside the assets directory."""
        return self.assets_directory / relative

    def card_path(self, card_value: str) -> Path:
        """Return the file that holds the art for one card value."""
        return self.cards_directory / card_value

    def validate_required_assets(self) -> list[str]:
        """Return a human readable list of the assets that are missing."""
        required = [CARD_BACK_FILE, LOGO_FILE]
        required.extend(BACKGROUND_FILES.values())
        required.extend(ICON_FILES.values())
        missing = [name for name in required if not self.path_for(name).is_file()]
        missing.extend(
            f"images/cards/{value}"
            for value in config.CARD_VALUES
            if not self.card_path(value).is_file()
        )
        for name in (theme.HEADING_FONT_FILE, theme.BODY_FONT_FILE):
            if not Path(name).is_file():
                missing.append(f"fonts/{Path(name).name}")
        for name in missing:
            self.__record_missing(name)
        return missing

    def __record_missing(self, label: object) -> None:
        """Warn about one missing asset only once."""
        message = f"Missing or unreadable asset: {label}"
        if message in self.warnings:
            return
        self.warnings.append(message)

    def __load(self, path: Path) -> Image.Image | None:
        """Read one image file once and keep it in memory."""
        key = ("file", str(path))
        if key in self._pil_cache:
            return self._pil_cache[key]

        try:
            with Image.open(path) as handle:
                image = handle.convert("RGBA")
        except (FileNotFoundError, OSError, ValueError):
            self.__record_missing(path.name)
            image = None
        self._pil_cache[key] = image  # type: ignore[assignment]
        return image

    # -- caches --------------------------------------------------------------

    def __photo(self, key: object, builder) -> ImageTk.PhotoImage:
        """Return a cached PhotoImage, building it on first use."""
        cached = self._photo_cache.get(key)
        if cached is not None:
            return cached
        photo = ImageTk.PhotoImage(builder())
        self._photo_cache[key] = photo
        return photo

    # -- geometry helpers ----------------------------------------------------

    @staticmethod
    def fit_within(image: Image.Image, width: int, height: int) -> Image.Image:
        """Scale an image down so it fits inside a box, keeping its ratio."""
        ratio = min(width / image.width, height / image.height)
        size = (max(1, round(image.width * ratio)), max(1, round(image.height * ratio)))
        return image.resize(size, Image.LANCZOS)

    @staticmethod
    def cover(image: Image.Image, width: int, height: int) -> Image.Image:
        """Scale an image to fill a box, cropping the overflow evenly."""
        ratio = max(width / image.width, height / image.height)
        resized = image.resize(
            (max(width, round(image.width * ratio)), max(height, round(image.height * ratio))),
            Image.LANCZOS,
        )
        left = (resized.width - width) // 2
        top = (resized.height - height) // 2
        return resized.crop((left, top, left + width, top + height))

    @staticmethod
    def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
        """Return a greyscale mask with rounded corners."""
        mask = Image.new("L", size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle(
            (0, 0, size[0] - 1, size[1] - 1), radius=max(0, radius), fill=255
        )
        return mask

    # -- panels --------------------------------------------------------------

    def panel(
        self,
        width: int,
        height: int,
        radius: int,
        fill: str,
        border: str | None = None,
        border_width: int = 0,
    ) -> ImageTk.PhotoImage:
        """Return a rounded rectangle image, optionally outlined."""
        key = ("panel", width, height, radius, fill, border, border_width)
        return self.__photo(
            key,
            lambda: self.__build_panel(width, height, radius, fill, border, border_width),
        )

    def __build_panel(
        self,
        width: int,
        height: int,
        radius: int,
        fill: str,
        border: str | None,
        border_width: int,
    ) -> Image.Image:
        """Draw one rounded rectangle."""
        width, height = max(1, width), max(1, height)
        image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        inset = max(0, border_width // 2)
        draw.rounded_rectangle(
            (inset, inset, width - 1 - inset, height - 1 - inset),
            radius=max(0, radius),
            fill=fill,
            outline=border,
            width=max(0, border_width),
        )
        return image

    def circle(self, diameter: int, fill: str, border: str | None = None) -> ImageTk.PhotoImage:
        """Return a filled circle image."""
        return self.panel(diameter, diameter, diameter // 2, fill, border, 0)

    # -- artwork -------------------------------------------------------------

    def background(self, name: str, width: int, height: int) -> ImageTk.PhotoImage:
        """Return a background image cropped to the window with a readable scrim."""
        relative = BACKGROUND_FILES.get(name, BACKGROUND_FILES["main_menu"])
        key = ("background", name, width, height)
        return self.__photo(
            key, lambda: self.__build_background(relative, width, height)
        )

    def __build_background(self, relative: str, width: int, height: int) -> Image.Image:
        """Scale, crop and darken a background so text stays readable."""
        width, height = max(1, width), max(1, height)
        source = self.__load(self.path_for(relative))
        if source is None:
            canvas = Image.new("RGBA", (width, height), theme.Palette.INK)
        else:
            canvas = self.cover(source, width, height)

        gradient = Image.linear_gradient("L").resize((width, height))
        spread = self.scrim_bottom - self.scrim_top
        mask = gradient.point(lambda value: int(self.scrim_top + spread * value / 255))
        scrim = Image.new("RGBA", (width, height), theme.Palette.SCRIM)
        scrim.putalpha(mask)
        return Image.alpha_composite(canvas, scrim)

    def logo(self, width: int) -> ImageTk.PhotoImage:
        """Return the game logo scaled to the requested width."""
        key = ("logo", width)
        return self.__photo(key, lambda: self.__build_logo(width))

    def __build_logo(self, width: int) -> Image.Image:
        """Scale the logo and keep its aspect ratio."""
        source = self.__load(self.path_for(LOGO_FILE))
        if source is None:
            return self.__placeholder(max(1, width), max(1, width // 3), "LOGO")
        ratio = width / source.width
        height = max(1, round(source.height * ratio))
        return source.resize((max(1, width), height), Image.LANCZOS)

    def icon(self, name: str, size: int) -> ImageTk.PhotoImage:
        """Return a white icon scaled to a square box."""
        relative = ICON_FILES.get(name)
        key = ("icon", name, size)
        return self.__photo(key, lambda: self.__build_icon(relative, name, size))

    def __build_icon(self, relative: str | None, name: str, size: int) -> Image.Image:
        """Scale one icon inside a transparent square."""
        size = max(1, size)
        source = self.__load(self.path_for(relative)) if relative else None
        if source is None:
            self.__record_missing(name)
            return Image.new("RGBA", (size, size), (0, 0, 0, 0))
        fitted = self.fit_within(source, size, size)
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        canvas.paste(
            fitted,
            ((size - fitted.width) // 2, (size - fitted.height) // 2),
            fitted,
        )
        return canvas

    def card_back(
        self, width: int, height: int, edge: str | None = None
    ) -> ImageTk.PhotoImage:
        """Return the hidden-card face at the requested size."""
        key = ("card_back", width, height, edge)
        return self.__photo(key, lambda: self.__build_card_back(width, height, edge))

    def __build_card_back(
        self, width: int, height: int, edge: str | None = None
    ) -> Image.Image:
        """Crop the card back artwork into a rounded card."""
        width, height = max(1, width), max(1, height)
        radius = max(2, round(theme.CARD_RADIUS * min(width, height) / 140))
        source = self.__load(self.path_for(CARD_BACK_FILE))
        if source is None:
            canvas = self.__placeholder(width, height, "")
        else:
            canvas = self.cover(source, width, height)
        canvas = canvas.copy()
        canvas.putalpha(self.rounded_mask((width, height), radius))
        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle(
            (1, 1, width - 2, height - 2),
            radius=radius,
            outline=edge or theme.Palette.CARD_BACK_EDGE,
            width=max(1, theme.CARD_BORDER_WIDTH),
        )
        return canvas

    def card_face(
        self,
        card_value: str,
        width: int,
        height: int,
        edge: str | None = None,
        edge_width: int = 0,
    ) -> ImageTk.PhotoImage:
        """Return the character art of one card at the requested size."""
        key = ("card_face", card_value, width, height, edge, edge_width)
        return self.__photo(
            key, lambda: self.__build_card_face(card_value, width, height, edge, edge_width)
        )

    def __build_card_face(
        self,
        card_value: str,
        width: int,
        height: int,
        edge: str | None = None,
        edge_width: int = 0,
    ) -> Image.Image:
        """Place the character on a light rounded card, optionally edged."""
        width, height = max(1, width), max(1, height)
        radius = max(2, round(theme.CARD_RADIUS * min(width, height) / 140))
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        inset = max(0, int(edge_width)) if edge else 0
        if edge:
            draw.rounded_rectangle(
                (0, 0, width - 1, height - 1), radius=radius, fill=edge
            )
        draw.rounded_rectangle(
            (inset, inset, width - 1 - inset, height - 1 - inset),
            radius=max(2, radius - inset // 2),
            fill=theme.Palette.CARD_FACE,
            outline=theme.Palette.CARD_FACE_EDGE,
            width=0 if edge else max(1, theme.CARD_BORDER_WIDTH),
        )

        source = self.__load(self.card_path(card_value))
        if source is None:
            self.__draw_question_mark(canvas, width, height)
            return canvas

        padding = int(round(min(width, height) * theme.CARD_FACE_PADDING)) + inset
        art = self.fit_within(
            source, max(1, width - 2 * padding), max(1, height - 2 * padding)
        )
        canvas.paste(art, ((width - art.width) // 2, (height - art.height) // 2), art)
        return canvas

    def overlay(
        self,
        width: int,
        height: int,
        colour: str = theme.Palette.OVERLAY,
        alpha: int = 214,
    ) -> ImageTk.PhotoImage:
        """Return a translucent dark sheet used behind modal dialogs."""
        key = ("overlay", width, height, colour, alpha)
        return self.__photo(key, lambda: self.__build_overlay(width, height, colour, alpha))

    def __build_overlay(self, width: int, height: int, colour: str, alpha: int) -> Image.Image:
        """Draw one translucent rectangle."""
        image = Image.new("RGBA", (max(1, width), max(1, height)), colour)
        image.putalpha(max(0, min(255, int(alpha))))
        return image

    def placeholder(self, width: int, height: int, text: str = "?") -> ImageTk.PhotoImage:
        """Return a neutral image used when artwork cannot be found."""
        key = ("placeholder", width, height, text)
        return self.__photo(key, lambda: self.__placeholder(width, height, text))

    def __placeholder(self, width: int, height: int, text: str) -> Image.Image:
        """Draw a rounded grey block with an optional label."""
        width, height = max(1, width), max(1, height)
        radius = max(2, round(theme.CARD_RADIUS * min(width, height) / 140))
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle(
            (0, 0, width - 1, height - 1),
            radius=radius,
            fill=theme.Palette.PANEL_LIGHT,
            outline=theme.Palette.PANEL_BORDER,
            width=max(1, theme.CARD_BORDER_WIDTH),
        )
        if text:
            font = self.__placeholder_font(max(10, int(min(width, height) * 0.28)))
            try:
                draw.text(
                    (width / 2, height / 2),
                    text,
                    font=font,
                    fill=theme.Palette.TEXT_MUTED,
                    anchor="mm",
                )
            except (OSError, ValueError):
                pass
        return canvas

    def __draw_question_mark(self, canvas: Image.Image, width: int, height: int) -> None:
        """Mark a card whose character image is missing."""
        draw = ImageDraw.Draw(canvas)
        font = self.__placeholder_font(max(10, int(min(width, height) * 0.42)))
        try:
            draw.text(
                (width / 2, height / 2),
                "?",
                font=font,
                fill=theme.Palette.TEXT_DIM,
                anchor="mm",
            )
        except (OSError, ValueError):
            pass

    def __placeholder_font(self, size: int):
        """Return a font for placeholder text, falling back to Pillow's default."""
        if self._fallback_font is not None:
            return self._fallback_font
        try:
            self._fallback_font = ImageFont.truetype(str(theme.HEADING_FONT_FILE), size)
        except (OSError, ValueError):
            self._fallback_font = ImageFont.load_default()
        return self._fallback_font
