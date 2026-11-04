#!/usr/bin/env python3
"""Production Selenium scraper for health-diet.ru exercise catalog.

The target page renders the exercise picker with JavaScript. The scraper:
  * opens the page in Chrome via Selenium;
  * waits for .js-exersice-search-stop-scroll;
  * enumerates div.mod-group as exercise categories;
  * clicks each category and reads data-label from .mod-padding-element;
  * stores raw records immediately in an append-only checkpoint;
  * generates a stable Latin slug from the source exercise name;
  * translates exercise/category labels to EN + AZ in Gemini batches;
  * atomically rebuilds the final CSV from checkpoint + translation cache.

CSV columns:
    slug,name_ru,name_en,name_az,category_ru,category_en,category_az

Environment:
    GEMINI_API_KEY=<key>   optional while scraping, required for translation

The browser uses a dedicated persistent Chrome profile by default, so if the
site requires authentication you can log in once in the opened browser and
reuse the session on subsequent runs.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import os
import random
import re
import shutil
import sys
import time
from collections import OrderedDict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

try:
    from google import genai
    from google.genai import types as genai_types
except ImportError:
    genai = None  # type: ignore[assignment]
    genai_types = None  # type: ignore[assignment]

try:
    from selenium import webdriver
    from selenium.common.exceptions import (
        JavascriptException,
        NoSuchElementException,
        StaleElementReferenceException,
        TimeoutException,
        WebDriverException,
    )
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait
except ImportError:
    webdriver = None  # type: ignore[assignment]
    JavascriptException = RuntimeError  # type: ignore[assignment,misc]
    NoSuchElementException = RuntimeError  # type: ignore[assignment,misc]
    StaleElementReferenceException = RuntimeError  # type: ignore[assignment,misc]
    TimeoutException = RuntimeError  # type: ignore[assignment,misc]
    WebDriverException = RuntimeError  # type: ignore[assignment,misc]
    By = None  # type: ignore[assignment]
    EC = None  # type: ignore[assignment]
    WebDriverWait = None  # type: ignore[assignment]

try:
    from slugify import slugify
except ImportError:
    slugify = None  # type: ignore[assignment]


DEFAULT_URL = "https://health-diet.ru/diary/sportDiary/0/0/2026-10-06"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

CONTAINER_SELECTOR = ".js-exersice-search-stop-scroll"
GROUP_SELECTOR = "div.mod-group"
EXERCISE_SELECTOR = ".mod-padding-element[data-label]"

CSV_FIELDS = [
    "slug",
    "name_ru",
    "name_en",
    "name_az",
    "category_ru",
    "category_en",
    "category_az",
]

TRANSLATION_RESPONSE_SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "en": {"type": "string"},
            "az": {"type": "string"},
        },
        "required": ["id", "en", "az"],
    },
}


@dataclass(slots=True)
class Config:
    url: str
    output_csv: Path
    checkpoint_file: Path
    translation_cache: Path
    log_file: Path
    failures_file: Path
    browser_profile_dir: Path
    chrome_binary: str | None
    headless: bool
    page_timeout: float
    expand_timeout: float
    start_category: int | None
    max_categories: int | None
    max_exercises: int | None
    min_click_delay: float
    max_click_delay: float
    translate: bool
    translate_only: bool
    gemini_model: str
    translation_batch_size: int
    translation_retries: int
    translation_backoff_base: float
    translation_backoff_max: float


@dataclass(slots=True)
class Stats:
    categories_found: int = 0
    categories_processed: int = 0
    exercises_seen: int = 0
    exercises_new: int = 0
    exercises_skipped: int = 0
    categories_empty: int = 0
    translation_missing: int = 0


class CheckpointStore:
    """Append-only JSONL. Latest record for a source key wins."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> OrderedDict[str, dict]:
        result: OrderedDict[str, dict] = OrderedDict()
        if not self.path.exists():
            return result

        with self.path.open("r", encoding="utf-8") as fh:
            for line_no, raw in enumerate(fh, start=1):
                line = raw.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    logging.getLogger(__name__).warning(
                        "Повреждённая строка checkpoint %s:%s пропущена",
                        self.path,
                        line_no,
                    )
                    continue
                key = item.get("key")
                if isinstance(key, str) and key:
                    result[key] = item
        return result

    def append(self, item: dict) -> None:
        payload = json.dumps(item, ensure_ascii=False, separators=(",", ":"))
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(payload + "\n")
            fh.flush()
            os.fsync(fh.fileno())


class TranslationCache:
    """Persistent source text -> {en, az}."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.items: dict[str, dict[str, str]] = {}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return

        source = payload.get("items", payload) if isinstance(payload, dict) else {}
        if not isinstance(source, dict):
            return

        for text, translations in source.items():
            if not isinstance(text, str) or not isinstance(translations, dict):
                continue
            cleaned: dict[str, str] = {}
            for lang in ("en", "az"):
                value = translations.get(lang)
                if isinstance(value, str) and normalize_text(value):
                    cleaned[lang] = normalize_text(value)
            if cleaned:
                self.items[normalize_text(text)] = cleaned

    def get(self, text: str, lang: str) -> str:
        return self.items.get(normalize_text(text), {}).get(lang, "")

    def complete(self, text: str) -> bool:
        item = self.items.get(normalize_text(text), {})
        return bool(item.get("en") and item.get("az"))

    def set_pair(self, text: str, en: str, az: str) -> None:
        text = normalize_text(text)
        en = normalize_text(en)
        az = normalize_text(az)
        if not text or not en or not az:
            return
        self.items.setdefault(text, {})["en"] = en
        self.items[text]["az"] = az

    def save(self) -> None:
        atomic_write_json(
            self.path,
            {
                "version": 1,
                "provider": "gemini",
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "items": self.items,
            },
        )


class GeminiTranslatorService:
    """Batch EN+AZ translator with cache and circuit breaker."""

    def __init__(
        self,
        cache: TranslationCache,
        config: Config,
        logger: logging.Logger,
    ) -> None:
        self.cache = cache
        self.config = config
        self.logger = logger
        self.disabled_for_run = False
        self.client = None

        if not config.translate:
            return

        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            if config.translate_only:
                raise RuntimeError(
                    "Для --translate-only требуется GEMINI_API_KEY в окружении."
                )
            self.disabled_for_run = True
            self.logger.warning(
                "GEMINI_API_KEY не задан. Упражнения будут собраны без новых "
                "переводов; затем запустите --translate-only."
            )
            return

        if genai is None or genai_types is None:
            if config.translate_only:
                raise RuntimeError(
                    "Нужен пакет google-genai: python -m pip install google-genai"
                )
            self.disabled_for_run = True
            self.logger.warning(
                "google-genai не установлен. Скрапинг продолжится без переводов."
            )
            return

        self.client = genai.Client(api_key=api_key)

    def translate_missing(self, texts: Iterable[str], *, force: bool = False) -> None:
        if not self.config.translate:
            return
        if self.disabled_for_run and not force:
            return
        if self.client is None:
            return

        unique = list(
            dict.fromkeys(
                normalize_text(value) for value in texts if normalize_text(value)
            )
        )
        missing = [text for text in unique if not self.cache.complete(text)]
        if not missing:
            return

        self.logger.info(
            "Gemini: нужно перевести %s уникальных строк упражнений/категорий (EN+AZ)",
            len(missing),
        )

        for batch_number, chunk in enumerate(
            chunks(missing, self.config.translation_batch_size), start=1
        ):
            try:
                pairs = self._translate_chunk(chunk)
            except KeyboardInterrupt:
                raise
            except Exception as exc:
                self.logger.error(
                    "Gemini batch #%s не удался: %s. Переводы отключены до конца "
                    "текущего запуска; raw-данные продолжат сохраняться. Позже "
                    "выполните --translate-only.",
                    batch_number,
                    exc,
                )
                self.disabled_for_run = True
                return

            for source, en, az in pairs:
                self.cache.set_pair(source, en, az)
            self.cache.save()

    def _translate_chunk(self, texts: list[str]) -> list[tuple[str, str, str]]:
        assert self.client is not None
        assert genai_types is not None

        payload = [{"id": str(i), "text": text} for i, text in enumerate(texts)]
        prompt = (
            "Translate each fitness exercise or exercise-category label into English "
            "and Azerbaijani. Preserve standard gym/strength-training terminology, "
            "body-part meaning, equipment, movement direction, grip/stance qualifiers, "
            "and left/right qualifiers. Do not invent instructions or explanations. "
            "If the source is already natural English, keep it as the English value. "
            "For Azerbaijani use natural modern Azerbaijani in Latin script. Return "
            "exactly one object for every input id.\n\nINPUT JSON:\n"
            + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        )

        last_error: Exception | None = None
        for attempt in range(1, self.config.translation_retries + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.config.gemini_model,
                    contents=prompt,
                    config=genai_types.GenerateContentConfig(
                        temperature=0,
                        response_mime_type="application/json",
                        response_schema=TRANSLATION_RESPONSE_SCHEMA,
                    ),
                )
                data = json.loads(response.text or "")
                return self._validate_response(texts, data)
            except KeyboardInterrupt:
                raise
            except Exception as exc:
                last_error = exc
                error_text = str(exc).lower()
                if "404" in error_text and (
                    "not_found" in error_text
                    or "not found" in error_text
                    or "no longer available" in error_text
                ):
                    raise RuntimeError(
                        f"Gemini model '{self.config.gemini_model}' недоступна: {exc}"
                    ) from exc

                if attempt >= self.config.translation_retries:
                    break
                delay = min(
                    self.config.translation_backoff_base * (2 ** (attempt - 1)),
                    self.config.translation_backoff_max,
                )
                delay += random.uniform(0, min(2.0, delay * 0.1))
                self.logger.warning(
                    "Gemini ошибка (%s/%s): %s; повтор через %.1f сек.",
                    attempt,
                    self.config.translation_retries,
                    exc,
                    delay,
                )
                time.sleep(delay)

        raise RuntimeError(
            f"Gemini не ответил после {self.config.translation_retries} попыток: "
            f"{last_error}"
        )

    @staticmethod
    def _validate_response(
        source_texts: list[str], data: object
    ) -> list[tuple[str, str, str]]:
        if not isinstance(data, list):
            raise ValueError("Gemini вернул не JSON-массив")

        by_id: dict[str, dict] = {}
        for item in data:
            if isinstance(item, dict):
                item_id = str(item.get("id", ""))
                if item_id:
                    by_id[item_id] = item

        result: list[tuple[str, str, str]] = []
        for index, source in enumerate(source_texts):
            item = by_id.get(str(index))
            if item is None:
                raise ValueError(f"Нет перевода для id={index}")
            en = normalize_text(str(item.get("en", "")))
            az = normalize_text(str(item.get("az", "")))
            if not en or not az:
                raise ValueError(f"Пустой перевод для id={index}")
            result.append((source, en, az))
        return result


class ExerciseScraper:
    def __init__(self, config: Config, logger: logging.Logger) -> None:
        self.config = config
        self.logger = logger
        self.checkpoint = CheckpointStore(config.checkpoint_file)
        self.records = self.checkpoint.load()
        self.translation_cache = TranslationCache(config.translation_cache)
        self.translator = GeminiTranslatorService(
            self.translation_cache, config, logger
        )
        self.stats = Stats()
        self.driver = None
        self.slug_to_key: dict[str, str] = {}
        for key, record in self.records.items():
            value = normalize_text(str(record.get("slug", "")))
            if value:
                self.slug_to_key[value] = key

    def run(self) -> None:
        self.logger.info("Checkpoint: уже сохранено упражнений: %s", len(self.records))
        self.export_csv()

        if self.config.translate_only:
            self.logger.info("Режим --translate-only: браузер не запускается")
            self._translate_all_known_texts(force=True)
            self.export_csv()
            self.print_summary(interrupted=False)
            return

        interrupted = False
        try:
            self.driver = self._create_driver()
            self.logger.info("Открываю страницу тренировок: %s", self.config.url)
            self.driver.get(self.config.url)
            self._wait_document_ready()
            container = self._wait_for_container_with_auth_fallback()

            categories = self._read_category_names(container)
            self.stats.categories_found = len(categories)
            if not categories:
                raise RuntimeError(
                    f"В {CONTAINER_SELECTOR} не найдено ни одного {GROUP_SELECTOR}"
                )

            self.logger.info("Найдено категорий упражнений: %s", len(categories))
            start_category = self._resolve_start_category(len(categories))
            stop_exclusive = len(categories)
            if self.config.max_categories is not None:
                stop_exclusive = min(
                    stop_exclusive,
                    start_category - 1 + self.config.max_categories,
                )

            self.logger.info(
                "Старт с категории %s/%s; к обработке: %s",
                start_category,
                len(categories),
                max(0, stop_exclusive - (start_category - 1)),
            )

            for index in range(start_category - 1, stop_exclusive):
                if self._exercise_limit_reached():
                    break
                self._process_category(
                    index=index,
                    category_name=categories[index],
                    total_categories=len(categories),
                )

        except KeyboardInterrupt:
            interrupted = True
            self.logger.warning(
                "Остановка пользователем. Сохраняю checkpoint/cache/CSV; "
                "новые сетевые переводы не запускаются."
            )
        finally:
            self.translation_cache.save()
            self.export_csv()
            if self.driver is not None:
                try:
                    self.driver.quit()
                except Exception:
                    pass
            self.print_summary(interrupted=interrupted)

    def _create_driver(self):
        if webdriver is None:
            raise RuntimeError(
                "Selenium не установлен. Выполните: python -m pip install selenium"
            )

        options = webdriver.ChromeOptions()
        options.add_argument("--window-size=1440,1200")
        options.add_argument("--lang=ru-RU")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-popup-blocking")

        if self.config.headless:
            options.add_argument("--headless=new")

        profile = self.config.browser_profile_dir.resolve()
        profile.mkdir(parents=True, exist_ok=True)
        options.add_argument(f"--user-data-dir={profile}")

        binary = self.config.chrome_binary or detect_chrome_binary()
        if binary:
            options.binary_location = binary
            self.logger.info("Chrome binary: %s", binary)

        try:
            driver = webdriver.Chrome(options=options)
        except WebDriverException as exc:
            raise RuntimeError(
                "Не удалось запустить Chrome через Selenium. Убедитесь, что "
                "Chrome/Chromium установлен. Selenium 4 использует Selenium Manager "
                f"для драйвера автоматически. Исходная ошибка: {exc}"
            ) from exc

        driver.set_page_load_timeout(self.config.page_timeout)
        return driver

    def _wait_document_ready(self) -> None:
        assert self.driver is not None
        WebDriverWait(self.driver, self.config.page_timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    def _wait_for_container_with_auth_fallback(self):
        assert self.driver is not None
        try:
            return WebDriverWait(self.driver, self.config.page_timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, CONTAINER_SELECTOR))
            )
        except TimeoutException:
            self._save_debug_artifacts("container-not-found")
            if self.config.headless or not sys.stdin.isatty():
                raise RuntimeError(
                    f"Не найден {CONTAINER_SELECTOR} после выполнения JavaScript. "
                    "Возможно, сайту нужна авторизация. Запустите без --headless, "
                    "войдите в аккаунт один раз и повторите запуск; профиль браузера "
                    f"сохраняется в {self.config.browser_profile_dir}."
                )

            self.logger.warning(
                "Контейнер %s не найден. Если сайт просит авторизацию, войдите "
                "в открытом Chrome. После того как страница дневника тренировок "
                "полностью откроется, вернитесь в терминал.",
                CONTAINER_SELECTOR,
            )
            input("После авторизации/загрузки страницы нажмите Enter: ")
            self.driver.get(self.config.url)
            self._wait_document_ready()
            try:
                return WebDriverWait(self.driver, max(60.0, self.config.page_timeout)).until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, CONTAINER_SELECTOR)
                    )
                )
            except TimeoutException as exc:
                self._save_debug_artifacts("container-not-found-after-login")
                raise RuntimeError(
                    f"После авторизации {CONTAINER_SELECTOR} всё равно не найден. "
                    "Смотрите debug HTML/PNG рядом со скриптом."
                ) from exc

    def _read_category_names(self, container) -> list[str]:
        groups = container.find_elements(By.CSS_SELECTOR, GROUP_SELECTOR)
        names: list[str] = []
        for index, group in enumerate(groups, start=1):
            name = self._category_text(group)
            if not name:
                self.logger.warning("Категория #%s имеет пустой текст и пропущена", index)
                name = f"__EMPTY_CATEGORY_{index}__"
            names.append(name)
        return names

    @staticmethod
    def _category_text(group) -> str:
        try:
            visible = normalize_text(group.text)
        except StaleElementReferenceException:
            return ""
        if visible:
            # Обычно .mod-group содержит одну строку. Если внутри есть служебный
            # счётчик/стрелка на новой строке, название категории остаётся первой.
            first = normalize_text(visible.splitlines()[0])
            if first:
                return first
        try:
            raw = normalize_text(group.get_attribute("textContent") or "")
        except StaleElementReferenceException:
            return ""
        return normalize_text(raw.splitlines()[0]) if raw else ""

    def _process_category(
        self,
        *,
        index: int,
        category_name: str,
        total_categories: int,
    ) -> None:
        assert self.driver is not None

        absolute_number = index + 1
        if category_name.startswith("__EMPTY_CATEGORY_"):
            self.logger.warning(
                "Категория %s/%s пропущена: пустое имя",
                absolute_number,
                total_categories,
            )
            return

        self.logger.info(
            "Категория %s/%s: %s",
            absolute_number,
            total_categories,
            category_name,
        )

        before_visible = self._visible_exercise_labels()
        group = self._group_by_index(index)
        self._scroll_to(group)
        self._click(group)
        self._click_delay()

        labels = self._wait_exercises_for_group(index, before_visible)
        labels = list(dict.fromkeys(normalize_text(x) for x in labels if normalize_text(x)))
        self.stats.exercises_seen += len(labels)

        if not labels:
            self.stats.categories_empty += 1
            self._record_failure(
                "empty_category",
                {
                    "category_number": absolute_number,
                    "category_ru": category_name,
                },
            )
            self.logger.warning(
                "Категория '%s': после клика не найдено ни одного data-label",
                category_name,
            )
            return

        self.logger.info("Найдено упражнений в категории: %s", len(labels))

        new_texts: list[str] = [category_name]
        added = 0
        for exercise_name in labels:
            if self._exercise_limit_reached():
                break

            key = make_source_key(category_name, exercise_name)
            if key in self.records:
                self.stats.exercises_skipped += 1
                continue

            slug_value = self._make_unique_slug(exercise_name, category_name, key)
            record = {
                "key": key,
                "slug": slug_value,
                "name_ru": exercise_name,
                "category_ru": category_name,
                "category_number": absolute_number,
                "source_url": self.config.url,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
            }
            self.checkpoint.append(record)
            self.records[key] = record
            self.slug_to_key[slug_value] = key
            self.stats.exercises_new += 1
            added += 1
            new_texts.append(exercise_name)

        # Raw data is already durable before any external translation request.
        self.export_csv()
        if added:
            self.translator.translate_missing(new_texts)
            self.export_csv()

        self.stats.categories_processed += 1
        self.logger.info(
            "Категория завершена: %s | новых: %s | всего checkpoint: %s",
            category_name,
            added,
            len(self.records),
        )

        # Best-effort collapse. If this UI does not support collapse, the next
        # iteration still isolates the clicked group through DOM-local lookup.
        try:
            group = self._group_by_index(index)
            self._click(group)
            self._click_delay(short=True)
        except Exception:
            pass

    def _group_by_index(self, index: int):
        assert self.driver is not None
        container = WebDriverWait(self.driver, self.config.page_timeout).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, CONTAINER_SELECTOR))
        )
        groups = container.find_elements(By.CSS_SELECTOR, GROUP_SELECTOR)
        if index >= len(groups):
            raise RuntimeError(
                f"DOM изменился: ожидалась категория index={index}, найдено групп={len(groups)}"
            )
        return groups[index]

    def _wait_exercises_for_group(
        self,
        group_index: int,
        before_visible: set[str],
    ) -> list[str]:
        deadline = time.monotonic() + self.config.expand_timeout
        last_labels: list[str] = []

        while time.monotonic() < deadline:
            try:
                group = self._group_by_index(group_index)
                elements = self._elements_belonging_to_group(group)
                labels = self._labels_from_elements(elements, visible_only=True)
                if labels:
                    return labels

                # Fallback for implementations that render expanded exercises in
                # a shared list outside the .mod-group subtree/sibling block.
                now_visible = self._visible_exercise_labels()
                changed = [label for label in now_visible if label not in before_visible]
                if changed:
                    return changed
                if now_visible:
                    last_labels = list(now_visible)
            except (StaleElementReferenceException, NoSuchElementException):
                pass
            time.sleep(0.20)

        # If the widget keeps one common visible list and replaces it with an
        # identical label set, returning the final visible list is safer than
        # discarding a real category entirely.
        return last_labels

    def _elements_belonging_to_group(self, group) -> list:
        assert self.driver is not None
        script = r"""
            const group = arguments[0];
            const selector = '.mod-padding-element[data-label]';
            const out = [];
            const seen = new Set();

            function add(el) {
                if (!el || seen.has(el)) return;
                seen.add(el);
                out.push(el);
            }

            group.querySelectorAll(selector).forEach(add);

            let node = group.nextElementSibling;
            while (node) {
                if (node.matches && node.matches('div.mod-group')) break;
                if (node.matches && node.matches(selector)) add(node);
                if (node.querySelectorAll) node.querySelectorAll(selector).forEach(add);
                node = node.nextElementSibling;
            }
            return out;
        """
        try:
            result = self.driver.execute_script(script, group)
            return list(result or [])
        except JavascriptException:
            return []

    @staticmethod
    def _labels_from_elements(elements: Iterable, *, visible_only: bool) -> list[str]:
        labels: list[str] = []
        for element in elements:
            try:
                if visible_only and not element.is_displayed():
                    continue
                value = normalize_text(element.get_attribute("data-label") or "")
            except StaleElementReferenceException:
                continue
            if value:
                labels.append(value)
        return list(dict.fromkeys(labels))

    def _visible_exercise_labels(self) -> set[str]:
        assert self.driver is not None
        try:
            container = self.driver.find_element(By.CSS_SELECTOR, CONTAINER_SELECTOR)
        except NoSuchElementException:
            return set()
        elements = container.find_elements(By.CSS_SELECTOR, EXERCISE_SELECTOR)
        return set(self._labels_from_elements(elements, visible_only=True))

    def _scroll_to(self, element) -> None:
        assert self.driver is not None
        try:
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block:'center', inline:'nearest'});",
                element,
            )
        except JavascriptException:
            pass

    def _click(self, element) -> None:
        assert self.driver is not None
        try:
            element.click()
            return
        except Exception:
            pass
        self.driver.execute_script("arguments[0].click();", element)

    def _click_delay(self, *, short: bool = False) -> None:
        low = self.config.min_click_delay
        high = self.config.max_click_delay
        if short:
            low = min(low, 0.15)
            high = min(high, 0.35)
        time.sleep(random.uniform(low, high))

    def _make_unique_slug(self, name: str, category: str, key: str) -> str:
        if slugify is None:
            raise RuntimeError(
                "python-slugify не установлен. Выполните: "
                "python -m pip install python-slugify"
            )

        base = normalize_text(slugify(name, lowercase=True, separator="-"))
        if not base:
            base = f"exercise-{key[:10]}"

        owner = self.slug_to_key.get(base)
        if owner is None or owner == key:
            return base

        # Deterministic collision suffix; resume does not change it.
        suffix = hashlib.sha1(f"{category}\0{name}".encode("utf-8")).hexdigest()[:8]
        candidate = f"{base}-{suffix}"
        counter = 2
        while candidate in self.slug_to_key and self.slug_to_key[candidate] != key:
            candidate = f"{base}-{suffix}-{counter}"
            counter += 1
        return candidate

    def _resolve_start_category(self, total: int) -> int:
        if self.config.start_category is not None:
            if not 1 <= self.config.start_category <= total:
                raise ValueError(
                    f"--start-category должен быть в диапазоне 1-{total}"
                )
            return self.config.start_category

        if not sys.stdin.isatty():
            return 1

        while True:
            raw = input(
                f"С какой категории начать? [1-{total}, Enter = 1]: "
            ).strip()
            if not raw:
                return 1
            if raw.isdigit() and 1 <= int(raw) <= total:
                return int(raw)
            print(f"Введите число от 1 до {total} или нажмите Enter.")

    def _exercise_limit_reached(self) -> bool:
        return (
            self.config.max_exercises is not None
            and self.stats.exercises_new >= self.config.max_exercises
        )

    def _translate_all_known_texts(self, *, force: bool) -> None:
        texts: list[str] = []
        for record in self.records.values():
            texts.append(str(record.get("name_ru", "")))
            texts.append(str(record.get("category_ru", "")))
        self.translator.translate_missing(texts, force=force)

    def export_csv(self) -> None:
        self.config.output_csv.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.config.output_csv.with_name(self.config.output_csv.name + ".tmp")
        incomplete = 0

        with tmp.open("w", encoding="utf-8-sig", newline="") as fh:
            writer = csv.DictWriter(
                fh,
                fieldnames=CSV_FIELDS,
                delimiter=",",
                quotechar='"',
                quoting=csv.QUOTE_MINIMAL,
            )
            writer.writeheader()
            for record in self.records.values():
                name_ru = normalize_text(str(record.get("name_ru", "")))
                category_ru = normalize_text(str(record.get("category_ru", "")))
                row = {
                    "slug": record.get("slug", ""),
                    "name_ru": name_ru,
                    "name_en": self.translation_cache.get(name_ru, "en"),
                    "name_az": self.translation_cache.get(name_ru, "az"),
                    "category_ru": category_ru,
                    "category_en": self.translation_cache.get(category_ru, "en"),
                    "category_az": self.translation_cache.get(category_ru, "az"),
                }
                if not all(
                    row[field]
                    for field in ("name_en", "name_az", "category_en", "category_az")
                ):
                    incomplete += 1
                writer.writerow(row)
            fh.flush()
            os.fsync(fh.fileno())

        os.replace(tmp, self.config.output_csv)
        self.stats.translation_missing = incomplete
        self.logger.info(
            "CSV обновлён: %s | строк: %s | строк с неполным переводом: %s",
            self.config.output_csv,
            len(self.records),
            incomplete,
        )

    def _record_failure(self, kind: str, payload: dict) -> None:
        item = {
            "kind": kind,
            "at": datetime.now(timezone.utc).isoformat(),
            **payload,
        }
        self.config.failures_file.parent.mkdir(parents=True, exist_ok=True)
        with self.config.failures_file.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")

    def _save_debug_artifacts(self, prefix: str) -> None:
        if self.driver is None:
            return
        html_path = Path(f"health_diet_exercises_{prefix}.html")
        png_path = Path(f"health_diet_exercises_{prefix}.png")
        try:
            html_path.write_text(self.driver.page_source, encoding="utf-8")
            self.logger.warning("Debug HTML: %s", html_path.resolve())
        except Exception:
            pass
        try:
            self.driver.save_screenshot(str(png_path))
            self.logger.warning("Debug screenshot: %s", png_path.resolve())
        except Exception:
            pass

    def print_summary(self, *, interrupted: bool) -> None:
        prefix = "ОСТАНОВЛЕН" if interrupted else "ЗАВЕРШЁН"
        self.logger.info(
            "%s | категории %s/%s | найдено упражнений: %s | новых: %s | "
            "пропущено existing: %s | всего CSV: %s | неполных переводов: %s",
            prefix,
            self.stats.categories_processed,
            self.stats.categories_found,
            self.stats.exercises_seen,
            self.stats.exercises_new,
            self.stats.exercises_skipped,
            len(self.records),
            self.stats.translation_missing,
        )


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").replace("\xa0", " ")).strip()


def make_source_key(category: str, exercise: str) -> str:
    raw = f"{normalize_text(category)}\0{normalize_text(exercise)}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def chunks(values: Sequence[str], size: int) -> Iterable[list[str]]:
    if size <= 0:
        raise ValueError("Размер batch должен быть > 0")
    for start in range(0, len(values), size):
        yield list(values[start : start + size])


def atomic_write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def detect_chrome_binary() -> str | None:
    for candidate in (
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
    ):
        value = shutil.which(candidate)
        if value:
            return value
    return None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Selenium scraper каталога упражнений health-diet.ru"
    )
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("health_diet_exercises.csv"),
    )
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path("health_diet_exercises_checkpoint.jsonl"),
    )
    parser.add_argument(
        "--translation-cache",
        type=Path,
        default=Path("health_diet_exercise_translations.json"),
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=Path("health_diet_exercises_parser.log"),
    )
    parser.add_argument(
        "--failures-file",
        type=Path,
        default=Path("health_diet_exercises_failures.jsonl"),
    )
    parser.add_argument(
        "--browser-profile-dir",
        type=Path,
        default=Path(".health_diet_selenium_profile"),
        help="Постоянный Chrome-профиль для cookies/login",
    )
    parser.add_argument(
        "--chrome-binary",
        default=None,
        help="Путь к Chrome/Chromium; обычно определяется автоматически",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Запуск Chrome без окна. Для первого запуска лучше без этого флага.",
    )
    parser.add_argument("--page-timeout", type=float, default=30.0)
    parser.add_argument("--expand-timeout", type=float, default=10.0)
    parser.add_argument("--start-category", type=int, default=None)
    parser.add_argument("--max-categories", type=int, default=None)
    parser.add_argument("--max-exercises", type=int, default=None)
    parser.add_argument("--min-click-delay", type=float, default=0.30)
    parser.add_argument("--max-click-delay", type=float, default=0.70)
    parser.add_argument(
        "--no-translate",
        action="store_true",
        help="Собирать только исходные названия без Gemini",
    )
    parser.add_argument(
        "--translate-only",
        action="store_true",
        help="Не запускать Selenium; перевести только записи из checkpoint",
    )
    parser.add_argument("--gemini-model", default=DEFAULT_GEMINI_MODEL)
    parser.add_argument("--translation-batch-size", type=int, default=80)
    parser.add_argument("--translation-retries", type=int, default=3)
    parser.add_argument("--translation-backoff-base", type=float, default=8.0)
    parser.add_argument("--translation-backoff-max", type=float, default=90.0)
    return parser


def configure_logging(path: Path) -> logging.Logger:
    path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("health_diet_exercises")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )
    stream = logging.StreamHandler()
    stream.setFormatter(formatter)
    file_handler = logging.FileHandler(path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(stream)
    logger.addHandler(file_handler)
    return logger


def config_from_args(args: argparse.Namespace) -> Config:
    if args.translate_only and args.no_translate:
        raise ValueError("--translate-only и --no-translate нельзя использовать вместе")
    if args.min_click_delay < 0 or args.max_click_delay < args.min_click_delay:
        raise ValueError("Некорректный диапазон click delay")
    if args.max_categories is not None and args.max_categories <= 0:
        raise ValueError("--max-categories должен быть > 0")
    if args.max_exercises is not None and args.max_exercises <= 0:
        raise ValueError("--max-exercises должен быть > 0")

    return Config(
        url=args.url,
        output_csv=args.output,
        checkpoint_file=args.checkpoint,
        translation_cache=args.translation_cache,
        log_file=args.log_file,
        failures_file=args.failures_file,
        browser_profile_dir=args.browser_profile_dir,
        chrome_binary=args.chrome_binary,
        headless=args.headless,
        page_timeout=args.page_timeout,
        expand_timeout=args.expand_timeout,
        start_category=args.start_category,
        max_categories=args.max_categories,
        max_exercises=args.max_exercises,
        min_click_delay=args.min_click_delay,
        max_click_delay=args.max_click_delay,
        translate=not args.no_translate,
        translate_only=args.translate_only,
        gemini_model=args.gemini_model,
        translation_batch_size=args.translation_batch_size,
        translation_retries=args.translation_retries,
        translation_backoff_base=args.translation_backoff_base,
        translation_backoff_max=args.translation_backoff_max,
    )


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        config = config_from_args(args)
    except ValueError as exc:
        parser.error(str(exc))
        return 2

    logger = configure_logging(config.log_file)
    try:
        scraper = ExerciseScraper(config, logger)
        scraper.run()
        return 0
    except KeyboardInterrupt:
        logger.warning("Остановлено пользователем")
        return 130
    except Exception:
        logger.exception("Критическая ошибка парсера упражнений")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
