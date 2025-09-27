import random
import string
from datetime import datetime, timezone, timedelta

def generate_transmission_date():
    """Gera data de transmissão no formato YYYY-MM-DD HH:MM:SS -03:00 (22 caracteres, fuso Brasília)."""
    brasilia_tz = timezone(timedelta(hours=-3))
    return datetime.now(brasilia_tz).strftime("%Y-%m-%d %H:%M:%S -03:00")

def generate_nsu_terminal():
    """Gera NSU de 20 dígitos: 6 randômicos + 14 de timestamp (YYYYMMDDHHMMSS)."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")  # 14 dígitos: YYYYMMDDHHMMSS
    prefix = ''.join(random.choices(string.digits, k=6))  # 6 dígitos randômicos
    return f"{prefix}{timestamp}"  # Total de 20 dígitos

def generate_cardholder_name():
    """Gera nome com 'qa automação' + letras maiúsculas aleatórias até 20 caracteres."""
    base = "qa automação"  # 12 caracteres
    remaining = 20 - len(base)  # Até 8 caracteres
    suffix_length = random.randint(0, remaining)
    suffix = ''.join(random.choices(string.ascii_uppercase, k=suffix_length))
    return base + suffix

def generate_amount():
    """Gera valor float entre 9.00 e 99999.99 com 2 casas decimais e último dígito ≠ 0."""
    while True:
        amount = round(random.uniform(9.00, 99999.99), 2)
        # Garante que o valor tem duas casas decimais
        decimal_str = f"{amount:.2f}".split('.')[-1]
        last_digit = int(decimal_str[-1])
        if last_digit != 0:
            return float(f"{amount:.2f}")
