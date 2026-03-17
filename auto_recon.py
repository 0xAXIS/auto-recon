#!/usr/bin/env python3
"""
auto_recon.py - Automated Reconnaissance Tool
Author: 0xAXIS
Version: 2.0
Description: Автоматическое сканирование сети с генерацией HTML-отчёта
"""

import subprocess
import sys
import os
import argparse
from datetime import datetime
import xml.etree.ElementTree as ET

def banner():
    """Выводит красивый баннер"""
    print("""
    ╔══════════════════════════════════════════════╗
    ║         auto_recon.py - v2.0                 ║
    ║     Automated Reconnaissance Tool            ║
    ║              Author: 0xAXIS                  ║
    ║         [ Ethical Hacking Use Only ]         ║
    ╚══════════════════════════════════════════════╝
    """)

def parse_arguments():
    """Разбирает аргументы командной строки"""
    parser = argparse.ArgumentParser(description='Автоматическая разведка сети')
    parser.add_argument('-t', '--target', required=True,
                        help='Целевой IP или диапазон (например, 192.168.56.102)')
    parser.add_argument('-p', '--ports', default='1-1000',
                        help='Диапазон портов (по умолчанию: 1-1000)')
    parser.add_argument('-o', '--output', default='recon_report',
                        help='Имя выходного файла (без расширения)')
    return parser.parse_args()

def run_nmap_scan(target, ports):
    """Запускает Nmap сканирование и возвращает путь к XML-файлу"""
    print(f"[*] Запускаем Nmap сканирование {target} (порты {ports})...")
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    xml_file = f"/tmp/nmap_scan_{timestamp}.xml"
    
    cmd = [
        'nmap',
        '-sV',  # определение версий
        '-sS',  # SYN scan
        '-Pn',  # не пинговать (считаем хост живым)
        '-T4',  # агрессивный тайминг
        '-p', ports,
        '-oX', xml_file,
        target
    ]
    
    print(f"[DEBUG] Команда: {' '.join(cmd)}")
    
    try:
        # Запускаем Nmap и ждем результат
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            print(f"[!] Ошибка Nmap: {result.stderr}")
            return None
            
        # Проверяем, создался ли файл
        if os.path.exists(xml_file):
            print(f"[+] Сканирование завершено. Результаты: {xml_file}")
            return xml_file
        else:
            print("[!] Файл с результатами не создан")
            return None
        
    except subprocess.TimeoutExpired:
        print("[!] Превышено время ожидания (5 минут)")
        return None
    except Exception as e:
        print(f"[!] Ошибка: {e}")
        return None

def parse_nmap_xml(xml_file):
    """Парсит XML-результаты Nmap и возвращает словарь с данными"""
    
    print(f"[*] Парсим результаты сканирования из {xml_file}...")
    
    if not os.path.exists(xml_file):
        print(f"[!] Файл {xml_file} не найден")
        return None
    
    results = {
        'target': '',
        'hostname': '',
        'os': '',
        'ports': []
    }
    
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # Получаем информацию о хосте
        host = root.find('host')
        if host is not None:
            # IP-адрес
            address = host.find('address')
            if address is not None:
                results['target'] = address.get('addr', '')
            
            # Hostname
            hostnames = host.find('hostnames')
            if hostnames is not None:
                hostname = hostnames.find('hostname')
                if hostname is not None:
                    results['hostname'] = hostname.get('name', '')
            
            # Определение ОС
            os_elem = host.find('os')
            if os_elem is not None:
                osmatch = os_elem.find('osmatch')
                if osmatch is not None:
                    results['os'] = osmatch.get('name', '')
        
        # Парсим порты
        ports_elem = host.find('ports')
        if ports_elem is not None:
            for port in ports_elem.findall('port'):
                port_info = {
                    'portid': port.get('portid'),
                    'protocol': port.get('protocol'),
                    'state': 'unknown',
                    'service': 'unknown',
                    'version': ''
                }
                
                # Состояние порта
                state = port.find('state')
                if state is not None:
                    port_info['state'] = state.get('state', 'unknown')
                
                # Информация о сервисе
                service = port.find('service')
                if service is not None:
                    port_info['service'] = service.get('name', 'unknown')
                    port_info['version'] = service.get('version', '')
                    if service.get('product'):
                        port_info['service'] = service.get('product')
                
                # Добавляем только открытые порты
                if port_info['state'] == 'open':
                    results['ports'].append(port_info)
        
        print(f"[+] Найдено {len(results['ports'])} открытых портов")
        return results
        
    except ET.ParseError as e:
        print(f"[!] Ошибка парсинга XML: {e}")
        return None
    except Exception as e:
        print(f"[!] Неожиданная ошибка: {e}")
        return None

def generate_html_report(results, output_file):
    """Генерирует красивый HTML-отчёт"""
    
    print(f"[*] Генерируем HTML-отчёт...")
    
    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Recon Report by 0xAXIS: {results['target']}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0a0e1a 0%, #1a1f2f 100%);
            color: #e0e0e0;
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: rgba(26, 31, 47, 0.95);
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0, 255, 0, 0.15);
            border: 1px solid #00ff00;
        }}
        h1 {{
            color: #00ff00;
            border-bottom: 2px solid #00ff00;
            padding-bottom: 15px;
            text-align: center;
            font-size: 2.5em;
            text-shadow: 0 0 10px rgba(0, 255, 0, 0.5);
        }}
        h2 {{
            color: #00cc00;
            margin-top: 30px;
            border-left: 4px solid #00ff00;
            padding-left: 15px;
        }}
        .executive-summary {{
            background: linear-gradient(135deg, #1a1f2f 0%, #252b3d 100%);
            border: 1px solid #00ff00;
            border-radius: 10px;
            padding: 25px;
            margin: 25px 0;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            text-align: center;
            margin-top: 20px;
        }}
        .stat-item {{
            background-color: #0f0f1f;
            padding: 20px;
            border-radius: 10px;
            border: 1px solid #00ff00;
        }}
        .stat-number {{
            font-size: 2.5em;
            color: #00ff00;
            font-weight: bold;
        }}
        .stat-label {{
            color: #aaa;
            margin-top: 5px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background-color: #0f0f1f;
            border-radius: 10px;
            overflow: hidden;
        }}
        th {{
            background-color: #00ff00;
            color: #0a0e1a;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }}
        td {{
            padding: 12px;
            border-bottom: 1px solid #333;
        }}
        tr:hover {{
            background-color: #1f2538;
        }}
        .os-block {{
            background-color: #0f0f1f;
            border-left: 4px solid #00ff00;
            padding: 20px;
            margin: 20px 0;
            border-radius: 0 10px 10px 0;
        }}
        .os-name {{
            font-size: 1.3em;
            color: #00ff00;
            margin: 0 0 10px 0;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            color: #666;
            font-size: 0.9em;
            border-top: 1px solid #333;
            padding-top: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 RECON REPORT by 0xAXIS</h1>
        
        <div class="executive-summary">
            <h2 style="margin-top: 0;">📊 Executive Summary</h2>
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-number">{len(results['ports'])}</div>
                    <div class="stat-label">Open Ports</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{results['os'] if results['os'] else 'N/A'}</div>
                    <div class="stat-label">OS Detection</div>
                </div>
                <div class="stat-item">
                    <div class="stat-number">{datetime.now().strftime('%Y-%m-%d')}</div>
                    <div class="stat-label">Scan Date</div>
                </div>
            </div>
        </div>

        <h2>🎯 Target Information</h2>
        <table>
            <tr><th>Property</th><th>Value</th></tr>
            <tr><td>IP Address</td><td>{results['target']}</td></tr>
            <tr><td>Hostname</td><td>{results['hostname'] if results['hostname'] else 'N/A'}</td></tr>
        </table>
"""

    if results['os']:
        html += f"""
        <h2>🖥️ Operating System Detection</h2>
        <div class="os-block">
            <p class="os-name">{results['os']}</p>
            <p style="color: #888; margin: 0;">Based on Nmap fingerprinting</p>
        </div>
"""

    html += """
        <h2>🌐 Open Ports</h2>
        <table>
            <thead>
                <tr>
                    <th>Port</th>
                    <th>Protocol</th>
                    <th>Service</th>
                    <th>Version</th>
                </tr>
            </thead>
            <tbody>
"""

    for port in results['ports']:
        html += f"""
                <tr>
                    <td>{port['portid']}</td>
                    <td>{port['protocol']}</td>
                    <td>{port['service']}</td>
                    <td>{port['version'] if port['version'] else 'unknown'}</td>
                </tr>"""

    html += """
            </tbody>
        </table>

        <h2>⚡ Recommendations</h2>
        <ul style="background-color: #0f0f1f; padding: 20px 40px; border-radius: 10px;">
            <li>🔍 Check for known vulnerabilities using <strong>searchsploit</strong> for detected services</li>
            <li>🔒 Close unnecessary ports to reduce attack surface</li>
            <li>📦 Update outdated software to latest versions</li>
            <li>🛡️ Implement firewall rules to restrict access</li>
        </ul>

        <div class="footer">
            Generated by auto_recon.py (0xAXIS) • Ethical Hacking Tool • Use Responsibly
        </div>
    </div>
</body>
</html>"""

    try:
        with open(output_file, 'w') as f:
            f.write(html)
        print(f"[+] HTML отчёт сохранён: {output_file}")
        return True
    except Exception as e:
        print(f"[!] Ошибка при сохранении HTML: {e}")
        return False

def main():
    """Главная функция"""
    banner()
    
    # Получаем аргументы
    args = parse_arguments()
    
    print(f"[+] Target: {args.target}")
    print(f"[+] Ports: {args.ports}")
    print(f"[+] Output: {args.output}\n")
    
    # ШАГ 1: Сканирование
    xml_file = run_nmap_scan(args.target, args.ports)
    if not xml_file:
        print("[!] Сканирование не удалось. Выход.")
        sys.exit(1)
    
    # ШАГ 2: Парсинг результатов
    results = parse_nmap_xml(xml_file)
    if not results:
        print("[!] Парсинг не удался. Выход.")
        # Удаляем временный файл перед выходом
        try:
            os.remove(xml_file)
        except:
            pass
        sys.exit(1)
    
    # ШАГ 3: Генерация HTML-отчёта
    html_file = f"{args.output}.html"
    success = generate_html_report(results, html_file)
    
    # ШАГ 4: Удаляем временный XML-файл
    try:
        os.remove(xml_file)
        print(f"[+] Временный файл {xml_file} удалён")
    except:
        pass
    
    if success:
        print(f"\n[✅] ГОТОВО! Отчёт: {html_file}")
        print(f"[*] Для просмотра: firefox {html_file}")
        print(f"[*] Или: firefox ./{html_file}")
    else:
        print("[!] Ошибка при создании отчёта")

if __name__ == "__main__":
    main()
