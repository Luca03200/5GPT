#!/usr/bin/env python3
"""SysAdmin Toolkit - Boîte à outils pour administrateurs système"""

import re
import sys
from typing import Dict
from datetime import datetime


class LogAnalyzer:
    """Outil 1: Analyseur de logs Apache/Nginx avec diagnostic"""
    
    def __init__(self):
        self.patterns = {
            "apache": r"^(\S+) (\S+) (\S+) \[([^\]]+)\] \"(\S+)\s?(\S+)?\s?(\S+)?\" (\d{3}|-) (\d+|-)",
            "nginx": r"^(\S+) - (\S+) \[([^\]]+)\] \"(\S+) (\S+) (\S+)\" (\d{3}) (\d+)"
        }
    
    def analyze(self, log_file: str, server_type: str = "apache") -> str:
        try:
            with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            stats = {"total": 0, "codes": {}, "ips": {}, "errors": []}
            pattern = self.patterns.get(server_type, self.patterns["apache"])
            for line in lines:
                match = re.match(pattern, line)
                if match:
                    stats["total"] += 1
                    status = match.group(8) if server_type == "apache" else match.group(7)
                    ip = match.group(1)
                    if status != "-":
                        stats["codes"][status] = stats["codes"].get(status, 0) + 1
                        stats["ips"][ip] = stats["ips"].get(ip, 0) + 1
            report = f"=== ANALYSE DE LOGS ===\nFichier: {log_file}\nRequêtes: {stats['total']}\n\nCodes:\n"
            for code, count in sorted(stats["codes"].items()):
                report += f"  {code}: {count}\n"
            report += "\nTop IPs:\n"
            for ip, count in sorted(stats["ips"].items(), key=lambda x: x[1], reverse=True)[:5]:
                report += f"  {ip}: {count}\n"
            return report
        except Exception as e:
            return f"Erreur: {e}"


class BashScriptGenerator:
    """Outil 2: Générateur de scripts Bash commentés"""
    
    def generate(self, script_type: str, params: Dict = None) -> str:
        params = params or {}
        if script_type == "backup":
            src = params.get("source", "/var/www")
            dst = params.get("destination", "/backup")
            return f"""#!/bin/bash
# Script de sauvegarde - {datetime.now().strftime("%Y-%m-%d")}
set -euo pipefail

SOURCE="{src}"
DEST="{dst}"
DATE=$(date +%Y%m%d_%H%M%S)

echo "📦 Début de la sauvegarde"
tar -czf "$DEST/backup_$DATE.tar.gz" "$SOURCE"
echo "✅ Sauvegarde terminée"
"""
        elif script_type == "monitoring":
            return """#!/bin/bash
# Script de monitoring système
echo "🔍 Monitoring système - $(date)"
echo "CPU: $(top -bn1 | grep Cpu)"
echo "Mémoire: $(free -h | grep Mem)"
echo "Disque: $(df -h / | tail -1)"
echo "✅ Monitoring terminé"
"""
        elif script_type == "deployment":
            app = params.get("app_name", "myapp")
            return f"""#!/bin/bash
# Script de déploiement pour {app}
echo "🚀 Déploiement de {app}"
git pull origin main
npm install --production
npm run build
pm2 restart {app}
echo "✅ Déploiement terminé"
"""
        elif script_type == "maintenance":
            return """#!/bin/bash
# Script de maintenance système
echo "🔧 Maintenance système"
sudo apt-get autoremove -y -qq
sudo apt-get autoclean -y -qq
echo "✅ Maintenance terminée"
"""
        return "Type non reconnu. Disponibles: backup, monitoring, deployment, maintenance"


class DockerfileGenerator:
    """Outil 3: Créateur de Dockerfile optimisés"""
    
    def generate(self, language: str, params: Dict = None) -> str:
        params = params or {}
        if language == "node":
            port = params.get("port", 3000)
            return f"""# Dockerfile Node.js optimisé
FROM node:18-alpine
WORKDIR /app

# Copie des dépendances
COPY package*.json ./
RUN npm ci --only=production && npm cache clean --force

# Copie du code
COPY . .

# Utilisateur non-root
RUN addgroup -g 1001 nodejs && adduser -S nodejs -u 1001
USER nodejs

EXPOSE {port}
CMD ["node", "index.js"]
"""
        elif language == "python":
            port = params.get("port", 8000)
            return f"""# Dockerfile Python optimisé
FROM python:3.11-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# Installation des dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code
COPY . .

# Utilisateur non-root
RUN useradd -m -u 1001 appuser
USER appuser

EXPOSE {port}
CMD ["python", "app.py"]
"""
        elif language == "php":
            return """# Dockerfile PHP-FPM optimisé
FROM php:8.2-fpm-alpine

# Extensions PHP
RUN apk add --no-cache postgresql-dev libzip-dev \
    && docker-php-ext-install pdo pdo_mysql pdo_pgsql zip opcache

# Composer
COPY --from=composer:latest /usr/bin/composer /usr/bin/composer

WORKDIR /var/www/html
COPY composer.json composer.lock ./
RUN composer install --no-dev --optimize-autoloader
COPY . .

USER www-data
EXPOSE 9000
CMD ["php-fpm"]
"""
        return "Langages disponibles: node, python, php"


class NetworkTroubleshooter:
    """Outil 4: Assistant troubleshooting réseau"""
    
    def diagnose(self, check_type: str = "full", target: str = None) -> str:
        target = target or "8.8.8.8"
        if check_type == "connectivity":
            return f"""
═══ TEST DE CONNECTIVITÉ ═══
Cible: {target}

1️⃣  Test de ping
   $ ping -c 4 {target}

2️⃣  Traceroute
   $ traceroute {target}

3️⃣  Vérification interface réseau
   $ ip addr show
   $ ip route show

4️⃣  Test de la passerelle
   $ ping -c 4 $(ip route | grep default | awk \'{{print $3}}\'))
"""
        elif check_type == "dns":
            return f"""
═══ DIAGNOSTIC DNS ═══
Domaine de test: {target}

1️⃣  Test de résolution
   $ nslookup {target}
   $ dig {target}

2️⃣  Serveurs DNS configurés
   $ cat /etc/resolv.conf

3️⃣  Test avec DNS publics
   $ nslookup {target} 8.8.8.8
   $ nslookup {target} 1.1.1.1

4️⃣  Vider le cache DNS
   $ sudo systemd-resolve --flush-caches
"""
        elif check_type == "ports":
            return f"""
═══ DIAGNOSTIC DES PORTS ═══
Cible: {target}

1️⃣  Ports ouverts (local)
   $ sudo netstat -tulpn
   $ sudo ss -tulpn

2️⃣  Scanner de ports (distant)
   $ nmap {target}
   $ nmap -p 80,443,22 {target}

3️⃣  Test de connexion
   $ telnet {target} 80
   $ nc -zv {target} 80

4️⃣  Processus sur un port
   $ sudo lsof -i :80
   $ sudo fuser 80/tcp
"""
        elif check_type == "firewall":
            return """
═══ DIAGNOSTIC FIREWALL ═══

1️⃣  État UFW
   $ sudo ufw status verbose

2️⃣  État iptables
   $ sudo iptables -L -n -v

3️⃣  État firewalld
   $ sudo firewall-cmd --state
   $ sudo firewall-cmd --list-all

4️⃣  Logs
   $ sudo tail -f /var/log/ufw.log
"""
        else:  # full
            return """
═══ DIAGNOSTIC RÉSEAU COMPLET ═══

#!/bin/bash
echo "Diagnostic réseau - $(date)"
echo "=============================="

echo "1️⃣  Configuration réseau"
ip addr show
ip route show

echo ""
echo "2️⃣  Test de connectivité"
ping -c 3 8.8.8.8

echo ""
echo "3️⃣  Test DNS"
nslookup google.com

echo ""
echo "4️⃣  Ports en écoute"
sudo netstat -tulpn | grep LISTEN

echo ""
echo "5️⃣  État firewall"
sudo ufw status 2>/dev/null || sudo iptables -L -n | head -20

echo ""
echo "✅ Diagnostic terminé"
"""


class InfrastructureDocGenerator:
    """Outil 5: Générateur de documentation d\'infrastructure"""
    
    def generate(self, doc_type: str, params: Dict = None) -> str:
        params = params or {}
        if doc_type == "server":
            name = params.get("name", "server-01")
            ip = params.get("ip", "192.168.1.100")
            return f"""# Documentation Serveur: {name}

**Date:** {datetime.now().strftime("%Y-%m-%d")}
**Maintenu par:** Équipe SysAdmin

## Informations générales

| Propriété | Valeur |
|-----------|--------|
| Nom | {name} |
| IP | {ip} |
| OS | Ubuntu 22.04 LTS |
| Environnement | Production |

## Spécifications

- **CPU:** 8 cores @ 2.4GHz
- **RAM:** 32 GB
- **Stockage:** 500 GB SSD

## Accès SSH

```bash
ssh admin@{ip}
# Port: 22
# Auth: Clés SSH uniquement
```

## Services installés

- nginx
- mysql
- php-fpm
- redis

## Maintenance

### Sauvegarde
```bash
# Sauvegarde quotidienne à 2h00
crontab -l | grep backup
```

### Mise à jour
```bash
sudo apt update && sudo apt upgrade -y
sudo reboot
```
"""
        elif doc_type == "network":
            return f"""# Documentation Réseau

**Date:** {datetime.now().strftime("%Y-%m-%d")}

## Topologie réseau

```
Internet
    │
    ├─ Firewall (203.0.113.1)
    │
    ├─ DMZ (192.168.10.0/24)
    │   ├─ Web Server 1 (192.168.10.10)
    │   └─ Web Server 2 (192.168.10.11)
    │
    └─ LAN Interne (192.168.1.0/24)
        ├─ Database (192.168.1.50)
        └─ Application (192.168.1.51)
```

## Plan d\'adressage

| Réseau | Plage IP | VLAN | Fonction |
|--------|----------|------|----------|
| DMZ | 192.168.10.0/24 | 10 | Serveurs publics |
| LAN | 192.168.1.0/24 | 1 | Réseau interne |

## Règles firewall

### Entrantes
```bash
# HTTP/HTTPS
allow from any to 192.168.10.0/24 port 80,443

# SSH (IP admin uniquement)
allow from 203.0.113.50 to any port 22
```

## Configuration DNS

| Enregistrement | Type | Valeur |
|----------------|------|--------|
| example.com | A | 203.0.113.10 |
| www.example.com | CNAME | example.com |
"""
        elif doc_type == "application":
            name = params.get("name", "MyApp")
            version = params.get("version", "1.0.0")
            return f"""# Documentation Application: {name}

**Version:** {version}
**Date:** {datetime.now().strftime("%Y-%m-%d")}

## Stack technique

- **Frontend:** React 18
- **Backend:** Node.js 18
- **Base de données:** PostgreSQL 15
- **Cache:** Redis 7

## Architecture

```
Client → Nginx → Node.js → PostgreSQL/Redis
```

## Déploiement

```bash
# Installation
git clone <repo>
npm install

# Configuration
cp .env.example .env

# Lancement
npm run build
npm start
```

## Monitoring

- Health check: http://localhost:3000/health
- Metrics: http://localhost:3000/metrics
"""
        elif doc_type == "security":
            return f"""# Documentation Sécurité

**Date:** {datetime.now().strftime("%Y-%m-%d")}

## Politique de sécurité

### Principes
1. Moindre privilège
2. Défense en profondeur
3. Mises à jour régulières
4. Audit et monitoring

## Gestion des accès

### SSH
```bash
# Clés uniquement (pas de mot de passe)
PasswordAuthentication no
PubkeyAuthentication yes
PermitRootLogin no
```

## Firewall

```bash
# Configuration UFW
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## SSL/TLS

```bash
# Let\'s Encrypt
sudo certbot --nginx -d example.com
sudo certbot renew --dry-run
```

## Monitoring

### Logs à surveiller
- /var/log/auth.log
- /var/log/ufw.log
- /var/log/nginx/access.log

## Checklist

### Mensuel
- [ ] Vérifier les mises à jour
- [ ] Analyser les logs
- [ ] Tester les sauvegardes
- [ ] Vérifier les certificats SSL
"""
        return "Types disponibles: server, network, application, security"


def main():
    """Point d\'entrée principal"""
    print("""
═══════════════════════════════════════════════════════════
          🛠️  SYSADMIN TOOLKIT  🛠️
═══════════════════════════════════════════════════════════
""")
    
    tools = {
        "1": ("Analyseur de logs Apache/Nginx", LogAnalyzer()),
        "2": ("Générateur de scripts Bash", BashScriptGenerator()),
        "3": ("Créateur de Dockerfile", DockerfileGenerator()),
        "4": ("Assistant troubleshooting réseau", NetworkTroubleshooter()),
        "5": ("Générateur de documentation", InfrastructureDocGenerator())
    }
    
    while True:
        print("\n═══ MENU PRINCIPAL ═══")
        for key, (name, _) in tools.items():
            print(f"  {key}. {name}")
        print("  0. Quitter")
        
        choice = input("\nVotre choix: ").strip()
        
        if choice == "0":
            print("\n👋 À bientôt!")
            break
        
        if choice not in tools:
            print("❌ Choix invalide")
            continue
        
        name, tool = tools[choice]
        print(f"\n{\"═\" * 60}")
        print(f"  {name}")
        print("═" * 60)
        
        if choice == "1":
            log_file = input("Chemin du fichier de logs: ").strip()
            server_type = input("Type de serveur (apache/nginx) [apache]: ").strip() or "apache"
            if log_file:
                print(tool.analyze(log_file, server_type))
        
        elif choice == "2":
            print("\nTypes: backup, monitoring, deployment, maintenance")
            script_type = input("Type de script: ").strip()
            params = {}
            if script_type == "backup":
                params["source"] = input("Source [/var/www]: ") or "/var/www"
                params["destination"] = input("Destination [/backup]: ") or "/backup"
            elif script_type == "deployment":
                params["app_name"] = input("Nom app [myapp]: ") or "myapp"
            result = tool.generate(script_type, params)
            print(result)
            if input("\nSauvegarder? (o/N): ").lower() == "o":
                filename = input("Nom du fichier [script.sh]: ") or "script.sh"
                with open(filename, "w") as f:
                    f.write(result)
                print(f"✅ Sauvegardé: {filename}")
        
        elif choice == "3":
            print("\nLanguages: node, python, php")
            language = input("Langage: ").strip()
            params = {}
            port_input = input("Port [défaut]: ").strip()
            if port_input:
                params["port"] = int(port_input)
            result = tool.generate(language, params)
            print(result)
            if input("\nSauvegarder? (o/N): ").lower() == "o":
                filename = input("Nom [Dockerfile]: ") or "Dockerfile"
                with open(filename, "w") as f:
                    f.write(result)
                print(f"✅ Sauvegardé: {filename}")
        
        elif choice == "4":
            print("\nTypes: connectivity, dns, ports, firewall, full")
            check_type = input("Type [full]: ").strip() or "full"
            target = input("Cible [8.8.8.8]: ").strip() or None
            print(tool.diagnose(check_type, target))
        
        elif choice == "5":
            print("\nTypes: server, network, application, security")
            doc_type = input("Type: ").strip()
            params = {}
            if doc_type == "server":
                params["name"] = input("Nom du serveur: ")
                params["ip"] = input("Adresse IP: ")
            elif doc_type == "application":
                params["name"] = input("Nom de l\'app: ")
                params["version"] = input("Version [1.0.0]: ") or "1.0.0"
            result = tool.generate(doc_type, params)
            print(result)
            if input("\nSauvegarder? (o/N): ").lower() == "o":
                filename = input("Nom [documentation.md]: ") or "documentation.md"
                with open(filename, "w") as f:
                    f.write(result)
                print(f"✅ Sauvegardé: {filename}")
        
        input("\nAppuyez sur Entrée pour continuer...")


if __name__ == "__main__":
    main()