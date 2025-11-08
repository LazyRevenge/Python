#!/usr/bin/env python3

try:
    import httpx
except ModuleNotFoundError:
    import pip
    pip.main(['install', '--quiet', 'httpx'])
    import httpx

import re
from urllib.parse import unquote

WIKI_URL = "https://ru.wikipedia.org/wiki/"


def get_content(name):
    try:
        url = WIKI_URL + name.replace(" ", "_")
        headers = {"User-Agent": "phil-wiki-bot/1.0 (https://example.com; student@urfu.ru)"}
        r = httpx.get(url, timeout=10, headers=headers)
        if r.status_code == 200:
            return r.text
        return None
    except Exception:
        return None


def extract_content(page):
    if not page:
        return (0, 0)
    start_match = re.search(r'<div id="mw-content-text"[^>]*>', page)
    if not start_match:
        return (0, 0)
    start = start_match.end()
    end = len(page)
    return (start, end)


def extract_links(page, begin, end):
    """
    Функция принимает на вход содержимое страницы и начало и конец интервала,
    задающего позицию содержимого статьи на странице и возвращает все имеющиеся
    ссылки на другие вики-страницы без повторений и с учётом регистра.
    """
    if not page or begin >= end:
        return []

    text = page[begin:end]

    pattern = re.compile(
        r'<\s*a[^>]+href\s*=\s*["\']\s*(/wiki/[^"\'>\s#]*)["\']',
        re.IGNORECASE
    )
    found = pattern.findall(text)

    links = set()
    for link in found:
        if not link.startswith("/wiki/"):
            continue
        link = link[len("/wiki/"):]
        if not link or ":" in link:
            continue
        link = unquote(link)
        if not link:
            continue
        links.add(link)
    return list(links)


def find_chain(start, finish):
    """
    Функция принимает на вход название начальной и конечной статьи
    и возвращает список переходов, позволяющий добраться из начальной
    статьи в конечную.
    """
    if not start or not finish:
        return None

    start = start.strip()
    finish = finish.strip()

    if start.lower().replace('ё', 'е').replace('Ё', 'Е') == \
       finish.lower().replace('ё', 'е').replace('Ё', 'Е'):
        return [start]

    visited = set()
    queue = [[start]]

    while queue:
        path = queue.pop(0)
        current = path[-1]

        current_key = current.lower().replace('ё', 'е').replace('Ё', 'Е')
        if current_key in visited:
            continue
        visited.add(current_key)

        page = get_content(current)
        if not page:
            continue

        begin, end = extract_content(page)
        links = extract_links(page, begin, end)

        for link in links:
            # Проверяем достижение цели с нормализацией
            if link.lower().replace('ё', 'е').replace('Ё', 'Е') == \
               finish.lower().replace('ё', 'е').replace('Ё', 'Е'):
                return path + [finish]
            # Добавляем в очередь, если ещё не посещали (по нормализованному ключу)
            link_key = link.lower().replace('ё', 'е').replace('Ё', 'Е')
            if link_key not in visited:
                queue.append(path + [link])

    return None

def main():
    pass


if __name__ == '__main__':
    main()