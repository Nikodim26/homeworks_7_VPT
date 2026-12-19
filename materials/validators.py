import re

from django.core.exceptions import ValidationError

YOUTUBE_PATTERN = re.compile(
    r"^https?://(www\.)?(youtube\.com/|m\.youtube\.com/|youtu\.be/)",
    flags=re.IGNORECASE,
)

URL_PATTERN = re.compile(
    r"https?://[^\s]+",
    flags=re.IGNORECASE,
)


def validate_no_external_links(value):
    """Запрещает ссылки на сторонние ресурсы, кроме youtube.com."""
    for url in URL_PATTERN.findall(value or ""):
        if not YOUTUBE_PATTERN.match(url):
            raise ValidationError(
                f"Ссылки на сторонние ресурсы запрещены: {url}. "
                "Разрешены только youtube.com."
            )
