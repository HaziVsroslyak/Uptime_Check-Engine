import re
import sys
import argparse
from pathlib import Path
import ipaddress
from typing import Set, List, Tuple

# Регулярное выражение для доменных имен (TLD от 2 до 63 символов, исключает совпадения с IP)
DOMAIN_REGEX = re.compile(
    r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}\b'
)

# Шаблон поиска кандидатов на IPv4/IPv6 с опциональной маской
IP_CANDIDATE_REGEX = re.compile(
    r'\b(?:(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?|[0-9a-fA-F:]{2,}(?:/\d{1,3})?)\b'
)


def parse_content(text: str) -> Tuple[Set[str], Set[ipaddress._BaseNetwork]]:
    """Извлекает валидные домены и IP-подсети из произвольного текста."""
    raw_domains = set(DOMAIN_REGEX.findall(text))
    raw_ips = set(IP_CANDIDATE_REGEX.findall(text))

    # Нормализация доменов в lowercase
    domains = {d.lower() for d in raw_domains}

    # Валидация и нормализация сетей через ipaddress
    networks = set()
    for candidate in raw_ips:
        try:
            # strict=False позволяет корректно обрабатывать неканонические записи (напр. 192.168.1.5/24 -> 192.168.1.0/24)
            net = ipaddress.ip_network(candidate, strict=False)
            networks.add(net)
        except ValueError:
            continue

    return domains, networks


def process_networks(networks: Set[ipaddress._BaseNetwork], collapse: bool) -> List[str]:
    """Дедуплицирует сети. При collapse=True поглощает вложенные диапазоны."""
    if collapse:
        # collapse_addresses требует отсортированные сети одного типа
        ipv4 = sorted([n for n in networks if isinstance(n, ipaddress.IPv4Network)])
        ipv6 = sorted([n for n in networks if isinstance(n, ipaddress.IPv6Network)])

        collapsed_v4 = list(ipaddress.collapse_addresses(ipv4))
        collapsed_v6 = list(ipaddress.collapse_addresses(ipv6))

        result = [str(n) for n in collapsed_v4 + collapsed_v6]
    else:
        result = [str(n) for n in sorted(networks)]

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Парсер текста с дедупликацией доменов и IP-подсетей."
    )
    parser.add_argument("input_file", type=Path, help="Путь к исходному текстовому файлу")
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="Путь для сохранения результата (по умолчанию вывод в stdout)"
    )
    parser.add_argument(
        "--collapse-subnets", action="store_true", default=False,
        help="Удалять подсети, поглощенные более крупными сетями, и объединять смежные"
    )

    args = parser.parse_args()

    if not args.input_file.is_file():
        sys.stderr.write(f"Ошибка: Файл '{args.input_file}' не найден.\n")
        sys.exit(1)

    try:
        content = args.input_file.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        sys.stderr.write(f"Ошибка чтения файла: {e}\n")
        sys.exit(1)

    domains, raw_networks = parse_content(content)
    unique_domains = sorted(domains)
    unique_networks = process_networks(raw_networks, collapse=args.collapse_subnets)

    output_lines = [
        "=== УНИКАЛЬНЫЕ ДОМЕНЫ ===",
        *unique_domains,
        "",
        "=== УНИКАЛЬНЫЕ IP-ПОДСЕТИ ===",
        *unique_networks
    ]
    output_text = "\n".join(output_lines)

    if args.output:
        try:
            args.output.write_text(output_text, encoding="utf-8")
            print(f"Готово. Доменов: {len(unique_domains)}, Сетей: {len(unique_networks)} -> {args.output}")
        except Exception as e:
            sys.stderr.write(f"Ошибка записи в файл: {e}\n")
            sys.exit(1)
    else:
        print(output_text)


if __name__ == "__main__":
    main()

