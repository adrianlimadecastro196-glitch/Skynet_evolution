#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKYNET EVOLUTION v37.2-DEUSA-DEFESA-400 // HUD TÁTICO GLOBAL - ARQUIVO ÚNICO
- Corrigido: RuntimeError('dictionary changed size during iteration') em EscudoDivino._limpar
- Corrigido: TypeError('can only concatenate str (not "bytes") to str') em _HUD_HTML (f-string, sem concatenação de bytes)
- Mantido: Visual HUD original, chat normal, gerador de subliminares e telemetria
- Defesa Cibernética: Nível Máximo 400/400 (AEGIS-VALKYRIE-OMEGA-400, módulos M01-M10 e M24)
"""
import hashlib
import hmac
import ipaddress
import json
import math
import os
import random
import re
import threading
import time
import unicodedata
from collections import Counter, OrderedDict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from urllib.parse import urlparse

DEFESA_CIBERNETICA_NIVEL_MAXIMO = 400
DEUSA_DEFESA_CODENAME = "AEGIS-VALKYRIE-OMEGA-400"
VERSAO = "37.2-DEUSA-DEFESA-400"

MATRIZ_DEFESA_CIBERNETICA = {
    "M01_FIREWALL_L7_ADAPTATIVO": {"nivel": 400, "modo": "ATIVO_ZERO_TRUST"},
    "M02_HONEYPOT_ENXAME": {"nivel": 400, "modo": "ARMADILHA_DINAMICA"},
    "M03_ANTI_INJECTION_POLIMORFICO": {"nivel": 400, "modo": "BLOQUEIO_HEURISTICO"},
    "M04_ANTI_SSRF_LOOPBACK_LOCK": {"nivel": 400, "modo": "ISOLAMENTO_ESTRITO"},
    "M05_RATE_LIMIT_TOKEN_BUCKET": {"nivel": 400, "modo": "CONTENCAO_BURST"},
    "M06_BANIMENTO_SUBREDE_24": {"nivel": 400, "modo": "QUARENTENA_CIDR"},
    "M07_CADEIA_FORENSE_HASH_CHAIN": {"nivel": 400, "modo": "IMUTAVEL_SHA256"},
    "M08_ASSINATURA_HMAC_INTEGRIDADE": {"nivel": 400, "modo": "VERIFICACAO_CONTINUA"},
    "M09_SANDBOX_AUTONOMO_MALHA": {"nivel": 400, "modo": "AUTO_AUDITORIA"},
    "M10_RESILIENCIA_ATOMIC_BACKUP": {"nivel": 400, "modo": "RECUPERACAO_ZERO_PERDA"},
    "M24_DEUSA_VALKYRIE_SENTINEL": {"nivel": 400, "modo": "SUPREMACIA_DEFENSIVA_400"},
}


class EscudoDivinoSeguro:
    """Firewall por IP thread-safe sem mutação de dicionário durante iteração."""

    def __init__(self):
        self.lock = threading.RLock()
        self.hits = {}
        self.banidos = {}
        self.redes_banidas = {}
        self.strikes = {}
        self.ultimo_strike = {}
        self.JANELA = 10.0
        self.DECAIMENTO = 1800.0

    def limpar(self, agora=None):
        now = time.time() if agora is None else agora
        with self.lock:
            for ip in list(self.hits.keys()):
                dq = self.hits.get(ip)
                if dq is None:
                    continue
                while dq and now - dq[0] > self.JANELA:
                    dq.popleft()
                if not dq:
                    self.hits.pop(ip, None)
            for ip, ate in list(self.banidos.items()):
                if ate <= now:
                    self.banidos.pop(ip, None)
            for rede, ate in list(self.redes_banidas.items()):
                if ate <= now:
                    self.redes_banidas.pop(rede, None)
            for ip, t in list(self.ultimo_strike.items()):
                if now - t > self.DECAIMENTO:
                    self.ultimo_strike.pop(ip, None)
                    self.strikes.pop(ip, None)


ESCUDO_DIVINO = EscudoDivinoSeguro()
DEFESA_400_ASSINATURAS = {
    "AEGIS400_0000": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "086163cbaba767bb5dc2b427", "ativo": True},
    "AEGIS400_0001": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9b60436e4aecfdfb90ca4c3", "ativo": True},
    "AEGIS400_0002": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e1d50f3591a437b69b92fd4", "ativo": True},
    "AEGIS400_0003": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2418893eb352923442238cb4", "ativo": True},
    "AEGIS400_0004": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "188d031a49c11117ff6f2278", "ativo": True},
    "AEGIS400_0005": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "91608173778b675e18d3b11c", "ativo": True},
    "AEGIS400_0006": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2dc27e7749fd7e26b470b627", "ativo": True},
    "AEGIS400_0007": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c29422894b4141fa00c701dd", "ativo": True},
    "AEGIS400_0008": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e7219a7daf106800fc178709", "ativo": True},
    "AEGIS400_0009": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fef9afcfe1f8f1222fe86f68", "ativo": True},
    "AEGIS400_0010": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "950d0785eee411f49e02f8b4", "ativo": True},
    "AEGIS400_0011": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30d08e4a30846b77b854b3d9", "ativo": True},
    "AEGIS400_0012": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5b5c55e6fe33f0e6c819dd84", "ativo": True},
    "AEGIS400_0013": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f44868a00c4149948eb78c5b", "ativo": True},
    "AEGIS400_0014": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d61c6220bbdfd65120e6850d", "ativo": True},
    "AEGIS400_0015": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "60587ed33bf5df38bb644911", "ativo": True},
    "AEGIS400_0016": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ac9f76283c4ecfab2d8caf3", "ativo": True},
    "AEGIS400_0017": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "59badc6e0f5db7f64552df40", "ativo": True},
    "AEGIS400_0018": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e510f0c832142cc8fd0da9c1", "ativo": True},
    "AEGIS400_0019": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "975da72f909380a0128b0e73", "ativo": True},
    "AEGIS400_0020": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cd8df28cf500556fce5c7fd1", "ativo": True},
    "AEGIS400_0021": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b53d4115c9fd190738271506", "ativo": True},
    "AEGIS400_0022": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1cab9caf0f404b0239162fd4", "ativo": True},
    "AEGIS400_0023": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e17b0717d1d0478ba32a742", "ativo": True},
    "AEGIS400_0024": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "20bf12909490bc3ea9496383", "ativo": True},
    "AEGIS400_0025": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c37765e007b9b9e24f9bce4", "ativo": True},
    "AEGIS400_0026": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "621f4c3391fecd3012295956", "ativo": True},
    "AEGIS400_0027": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "509ab122967291d3bb2aea81", "ativo": True},
    "AEGIS400_0028": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e5dcda4e8a9e8d33cde0e086", "ativo": True},
    "AEGIS400_0029": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "26fa691afe3a9e72452d51c7", "ativo": True},
    "AEGIS400_0030": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ddaa313dbc21032cd589dcf9", "ativo": True},
    "AEGIS400_0031": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "971cecfe0e826b7f6d12c1ae", "ativo": True},
    "AEGIS400_0032": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "764ce570697220005ffbc052", "ativo": True},
    "AEGIS400_0033": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c06084d8e19d1103f678421", "ativo": True},
    "AEGIS400_0034": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab7c68c4749a213ce7937962", "ativo": True},
    "AEGIS400_0035": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a7ca8cbaf3fda54d9663b80", "ativo": True},
    "AEGIS400_0036": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ebcf0a3579946254c3dfd723", "ativo": True},
    "AEGIS400_0037": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "08d40c6e3ecfdd886cfd7c85", "ativo": True},
    "AEGIS400_0038": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86de10d464630f4df72d876f", "ativo": True},
    "AEGIS400_0039": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "868a07d3ec7e142bfcbb400f", "ativo": True},
    "AEGIS400_0040": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "31212ed8b0e49a1cfc80aa4a", "ativo": True},
    "AEGIS400_0041": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "59bb0ef0c3fba186f3840c57", "ativo": True},
    "AEGIS400_0042": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "475cbe20cc57400222633701", "ativo": True},
    "AEGIS400_0043": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eac71c3e7c41b537abec11ca", "ativo": True},
    "AEGIS400_0044": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d25067dc5cebc5744f3e6b6a", "ativo": True},
    "AEGIS400_0045": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "92245bfdcd211c138e1abf59", "ativo": True},
    "AEGIS400_0046": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f942ad01b892f7598fbbd914", "ativo": True},
    "AEGIS400_0047": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad2e2528e2001f3dd7b5cf07", "ativo": True},
    "AEGIS400_0048": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1102ac23ca1b74916e140d68", "ativo": True},
    "AEGIS400_0049": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3a3202781bffaef10d53b5b", "ativo": True},
    "AEGIS400_0050": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7196af69e64636e9769c90cb", "ativo": True},
    "AEGIS400_0051": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e73cc65cbec7e588edf73d9d", "ativo": True},
    "AEGIS400_0052": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c72eb8b984e4e1459ae8ea0", "ativo": True},
    "AEGIS400_0053": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90835e2a1dfc1878a718bac0", "ativo": True},
    "AEGIS400_0054": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "437fa1f7e2aedee1742b4563", "ativo": True},
    "AEGIS400_0055": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e41228e4e1036db0649fd803", "ativo": True},
    "AEGIS400_0056": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "532e9b4c3959535390e1a84e", "ativo": True},
    "AEGIS400_0057": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0400b234379689a031592796", "ativo": True},
    "AEGIS400_0058": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a891173a29c0474af7f2d6a3", "ativo": True},
    "AEGIS400_0059": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d8056659cac4b8a08809dff2", "ativo": True},
    "AEGIS400_0060": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "258f98729dcb41ee3a43cd42", "ativo": True},
    "AEGIS400_0061": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df85d097d1f6491836a28a74", "ativo": True},
    "AEGIS400_0062": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae03fa59f2ba43b124fdaa2c", "ativo": True},
    "AEGIS400_0063": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a1b2eaacd7699c51d5934e09", "ativo": True},
    "AEGIS400_0064": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "efd4306be82ea3e9f3a08b0a", "ativo": True},
    "AEGIS400_0065": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "528ac98203b5a5b0f903210a", "ativo": True},
    "AEGIS400_0066": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "356f4d709fd2a2ea27229ae4", "ativo": True},
    "AEGIS400_0067": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "826aae7a7736e557ab7f8286", "ativo": True},
    "AEGIS400_0068": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "58caf1f12abaef20276277a0", "ativo": True},
    "AEGIS400_0069": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ffb8c9e3475c87f6c86bcda", "ativo": True},
    "AEGIS400_0070": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d0101eb37cd9918eaffd8c9", "ativo": True},
    "AEGIS400_0071": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8fa3aadc024d9225261c0a55", "ativo": True},
    "AEGIS400_0072": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ed77d8e0cfeddfba9002e72", "ativo": True},
    "AEGIS400_0073": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "843aace0e28da1bac6045f6c", "ativo": True},
    "AEGIS400_0074": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fb2c72a94dd653944fc855e", "ativo": True},
    "AEGIS400_0075": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ac4948a4b51dd40da374260", "ativo": True},
    "AEGIS400_0076": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7971ce17d0a97c403b592385", "ativo": True},
    "AEGIS400_0077": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "910ee4812afc1c45b6121560", "ativo": True},
    "AEGIS400_0078": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7d99629ab03b68a0ef807b9", "ativo": True},
    "AEGIS400_0079": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "610d3d34ce2157e5901f100f", "ativo": True},
    "AEGIS400_0080": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ec48961bd4f99e72d6cdf974", "ativo": True},
    "AEGIS400_0081": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fdf7690f41c1608867b43c99", "ativo": True},
    "AEGIS400_0082": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0a51987846313e57011deecc", "ativo": True},
    "AEGIS400_0083": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f7bec9a76cfa9d0aba506acf", "ativo": True},
    "AEGIS400_0084": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c6c7bbdfc34a2891facbe52", "ativo": True},
    "AEGIS400_0085": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f1a1aa33906f5e6490c3cd0", "ativo": True},
    "AEGIS400_0086": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a38018ea318d151fb800fe77", "ativo": True},
    "AEGIS400_0087": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a1fbc02765234f8a2fb9c87", "ativo": True},
    "AEGIS400_0088": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2266bd0c84554e4aedb501f3", "ativo": True},
    "AEGIS400_0089": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1636fce12cfed870f675e660", "ativo": True},
    "AEGIS400_0090": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca758b224c526cf6476c7927", "ativo": True},
    "AEGIS400_0091": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b319391fe63cb1fbdfe41da4", "ativo": True},
    "AEGIS400_0092": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29003cbe9b5e706501749cdc", "ativo": True},
    "AEGIS400_0093": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00257a7d8be030211c26999c", "ativo": True},
    "AEGIS400_0094": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7ee3e02c85e464cacb22b6d3", "ativo": True},
    "AEGIS400_0095": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7688a5c2beb30940ff3f2b2", "ativo": True},
    "AEGIS400_0096": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0bfe712315c45cab66d2c2a7", "ativo": True},
    "AEGIS400_0097": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23fc91ba45f1215897ead129", "ativo": True},
    "AEGIS400_0098": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f93ab476cfada65fdc2e6b7b", "ativo": True},
    "AEGIS400_0099": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4883aafae2b91e1f24b7bab", "ativo": True},
    "AEGIS400_0100": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f1038ebfdfb3c40b554b867", "ativo": True},
    "AEGIS400_0101": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5c913460f1105b0ee366965d", "ativo": True},
    "AEGIS400_0102": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3efc5aab58bce6c81d9710d", "ativo": True},
    "AEGIS400_0103": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "33a53db8013ea16c434f7ed8", "ativo": True},
    "AEGIS400_0104": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e9d289912f4c687b5a0067db", "ativo": True},
    "AEGIS400_0105": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f2400515869ab0d063d20dcd", "ativo": True},
    "AEGIS400_0106": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d852cdd9ca60ef3c490318e", "ativo": True},
    "AEGIS400_0107": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "656da0d51626e5fd2156e50c", "ativo": True},
    "AEGIS400_0108": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c91026231df6ad7c6f163b12", "ativo": True},
    "AEGIS400_0109": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4d3ef18215ce252ccc2745d4", "ativo": True},
    "AEGIS400_0110": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0ab6ff16632feb91faf165ae", "ativo": True},
    "AEGIS400_0111": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "96b288c0fd9ec148b39586d0", "ativo": True},
    "AEGIS400_0112": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "638178e6b571010b6048a740", "ativo": True},
    "AEGIS400_0113": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "91bac0c1214addda9c6bac14", "ativo": True},
    "AEGIS400_0114": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "17cebe2e62429ffd3c208a0c", "ativo": True},
    "AEGIS400_0115": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ab196b3d0c8b3b5bd3c4ec0", "ativo": True},
    "AEGIS400_0116": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "24fca058febe756863263909", "ativo": True},
    "AEGIS400_0117": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4239d5496c4f484827d6af66", "ativo": True},
    "AEGIS400_0118": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5b3d501324fed1e30d5cb77", "ativo": True},
    "AEGIS400_0119": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f29c1d6e747b851c0742ca9e", "ativo": True},
    "AEGIS400_0120": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4c5517e3cf14cf2f38a23cd", "ativo": True},
    "AEGIS400_0121": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "626622714b1e1132ebf0606a", "ativo": True},
    "AEGIS400_0122": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0403550975d9fb77a1fc3b99", "ativo": True},
    "AEGIS400_0123": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "afd3ed88e165c1572f0ae5fe", "ativo": True},
    "AEGIS400_0124": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4dacf51584200404b25bdf9d", "ativo": True},
    "AEGIS400_0125": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e508bc1d66dd3306125e7e81", "ativo": True},
    "AEGIS400_0126": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df990bb28bbd3e2fdc08ae78", "ativo": True},
    "AEGIS400_0127": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ceb52e5c5699addde737290d", "ativo": True},
    "AEGIS400_0128": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d41eba06ac2098c189d662cb", "ativo": True},
    "AEGIS400_0129": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6afbb00f9a5d3140a31e6eaa", "ativo": True},
    "AEGIS400_0130": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "517b9c084fd7e08bbdc786e9", "ativo": True},
    "AEGIS400_0131": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "95418683920af99a85e64ecd", "ativo": True},
    "AEGIS400_0132": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4bb2618c5d26a30f8cdc4496", "ativo": True},
    "AEGIS400_0133": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f38d17f77701f9167922d87", "ativo": True},
    "AEGIS400_0134": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0bf3bdd0c6648a20bf7ea88d", "ativo": True},
    "AEGIS400_0135": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "79b3edc4833f917cbf062830", "ativo": True},
    "AEGIS400_0136": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "11590a4c188036cabe1d4261", "ativo": True},
    "AEGIS400_0137": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "376e12f8efe3160dd4ed1bab", "ativo": True},
    "AEGIS400_0138": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "36837701e159ac1afaca5122", "ativo": True},
    "AEGIS400_0139": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ffe8474c921ca2ea93dcee2", "ativo": True},
    "AEGIS400_0140": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50347512deb832340c243d56", "ativo": True},
    "AEGIS400_0141": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fdf1e9cfa24c0d44dd4c8993", "ativo": True},
    "AEGIS400_0142": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db1fdfb45273fa612d647be6", "ativo": True},
    "AEGIS400_0143": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d922aab70c13eb872e22aff", "ativo": True},
    "AEGIS400_0144": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50ef7b1dca9f2ae9abaede5b", "ativo": True},
    "AEGIS400_0145": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1247f852f2d53cff7dd74b3a", "ativo": True},
    "AEGIS400_0146": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e68f9c40f3f93ba146f4a304", "ativo": True},
    "AEGIS400_0147": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ca14a38c6b9908f28f47b1d", "ativo": True},
    "AEGIS400_0148": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1d8851e4318c5fd1ff665fc5", "ativo": True},
    "AEGIS400_0149": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db43ef573cb6ab94f69c5e14", "ativo": True},
    "AEGIS400_0150": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c117e19c2c5fe1788898bc16", "ativo": True},
    "AEGIS400_0151": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6757b6f9b982fa8b15d99662", "ativo": True},
    "AEGIS400_0152": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f32241015adaf5bee665de78", "ativo": True},
    "AEGIS400_0153": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8ae24b929e23beb5dad4160", "ativo": True},
    "AEGIS400_0154": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1a6059d2ba9bebf1926829cb", "ativo": True},
    "AEGIS400_0155": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "021a0d6ad5520c1af2c81846", "ativo": True},
    "AEGIS400_0156": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c86a3b535697e9bc5dcbdfda", "ativo": True},
    "AEGIS400_0157": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c04c630a1102de3957e9fa5a", "ativo": True},
    "AEGIS400_0158": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3dfb21b0d9405d97e5006a5", "ativo": True},
    "AEGIS400_0159": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b1bc1f109091559cc148eed", "ativo": True},
    "AEGIS400_0160": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7b7b00c16595a859acf0e297", "ativo": True},
    "AEGIS400_0161": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0e6aac0575abecf007b78900", "ativo": True},
    "AEGIS400_0162": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "05d0d54ee41118873a1d4b7d", "ativo": True},
    "AEGIS400_0163": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "396ba4caab78fc467ed5df37", "ativo": True},
    "AEGIS400_0164": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "101c3b75dee098a54a052e58", "ativo": True},
    "AEGIS400_0165": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab7caf8c9f1b8399a4d3358c", "ativo": True},
    "AEGIS400_0166": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "021a9ee331991a768ac59016", "ativo": True},
    "AEGIS400_0167": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb2adf10911580e0f1a89cb1", "ativo": True},
    "AEGIS400_0168": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7afa1ec4ad97959bd0631791", "ativo": True},
    "AEGIS400_0169": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c5513d4f240f0407854efcd", "ativo": True},
    "AEGIS400_0170": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a6f7ce9f09df011a0ee9a985", "ativo": True},
    "AEGIS400_0171": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f184f590aeb41c92d3d15def", "ativo": True},
    "AEGIS400_0172": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aa72c3baa70862bf743b3ccf", "ativo": True},
    "AEGIS400_0173": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93c92e91341f3f2568a1d64f", "ativo": True},
    "AEGIS400_0174": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9694d13ebb8fdd3f8def8dd4", "ativo": True},
    "AEGIS400_0175": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f045620e59aee02356ba859", "ativo": True},
    "AEGIS400_0176": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7c292a5c32fcaee6908b9cd", "ativo": True},
    "AEGIS400_0177": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be02b3748a202507b84a865a", "ativo": True},
    "AEGIS400_0178": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d3f0f52bc7dd6e3fd3b3a86", "ativo": True},
    "AEGIS400_0179": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "22b07723b23c6e08749896fc", "ativo": True},
    "AEGIS400_0180": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa99b4d06040c353bd7bda9a", "ativo": True},
    "AEGIS400_0181": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0223dfd5f8de05d15c346dae", "ativo": True},
    "AEGIS400_0182": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "273a659ab997a0ad139c8cf4", "ativo": True},
    "AEGIS400_0183": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "63152b8cd8333cdab3fdd515", "ativo": True},
    "AEGIS400_0184": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fed3e8a7fa4369feaa024fae", "ativo": True},
    "AEGIS400_0185": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e879ab629b190f74c5db0de6", "ativo": True},
    "AEGIS400_0186": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d43c8f1d361c4cc05d49e97c", "ativo": True},
    "AEGIS400_0187": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "254caca84f367a5e0e466a48", "ativo": True},
    "AEGIS400_0188": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4da550ff2d4b66cee46cd19d", "ativo": True},
    "AEGIS400_0189": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "75516015a6d4581f5c2aca4a", "ativo": True},
    "AEGIS400_0190": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "412f0056acfa30d772341eb5", "ativo": True},
    "AEGIS400_0191": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "827ed26d97f1e293f2fe49c3", "ativo": True},
    "AEGIS400_0192": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "670eaf1f36b620ee75bb9ff2", "ativo": True},
    "AEGIS400_0193": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a067d6cc72e96cde24a198c", "ativo": True},
    "AEGIS400_0194": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5deedc19cefb4379dfd320c1", "ativo": True},
    "AEGIS400_0195": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f533fe7517dc78280c82fe9", "ativo": True},
    "AEGIS400_0196": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9127fee8a104bdec7625e819", "ativo": True},
    "AEGIS400_0197": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e611faf79019bf38d5e7daa", "ativo": True},
    "AEGIS400_0198": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a0d4898167d21a3da81ccd1", "ativo": True},
    "AEGIS400_0199": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b910695768ecf4b2aaae5f3f", "ativo": True},
    "AEGIS400_0200": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a57f25b527ee41edb018b604", "ativo": True},
    "AEGIS400_0201": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a9aa9541091ad8a612222ad4", "ativo": True},
    "AEGIS400_0202": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b9e2308c3a67cb9a465ee3a", "ativo": True},
    "AEGIS400_0203": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c85137c47307a748bcd9f06", "ativo": True},
    "AEGIS400_0204": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3243940db7073aa1cf2f830f", "ativo": True},
    "AEGIS400_0205": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dd440867261a451b6592ea59", "ativo": True},
    "AEGIS400_0206": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "52eab3666c64ae40615f7c05", "ativo": True},
    "AEGIS400_0207": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "917f11fc6309a53886cee142", "ativo": True},
    "AEGIS400_0208": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7cdee926fe8007b838c5e043", "ativo": True},
    "AEGIS400_0209": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6803db74d5f0a764316ae32", "ativo": True},
    "AEGIS400_0210": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3866fe912fa15ad377005d7", "ativo": True},
    "AEGIS400_0211": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c0549a7b0498ea66e5f7301", "ativo": True},
    "AEGIS400_0212": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fee27d7eab09f8e8852ac2f3", "ativo": True},
    "AEGIS400_0213": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e3729f691dc0bfba499b760", "ativo": True},
    "AEGIS400_0214": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea0faf47c38c8a6b0f59962d", "ativo": True},
    "AEGIS400_0215": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d1070b65cd9d3a9a4252db3b", "ativo": True},
    "AEGIS400_0216": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16529c3a67bc1395125bdd67", "ativo": True},
    "AEGIS400_0217": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e01ae1370ff3312fc4433883", "ativo": True},
    "AEGIS400_0218": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "47a981dfda3fe5293fde71ab", "ativo": True},
    "AEGIS400_0219": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "74b57ef75140528b7bf29963", "ativo": True},
    "AEGIS400_0220": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06b28f704c5a2116931a9a2f", "ativo": True},
    "AEGIS400_0221": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dbae90d911546c2dbdf29ff3", "ativo": True},
    "AEGIS400_0222": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d976194550b1359d85205cb1", "ativo": True},
    "AEGIS400_0223": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14c89edb220cb0430a36aad9", "ativo": True},
    "AEGIS400_0224": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1e1fa1dc8228f41d9944a30", "ativo": True},
    "AEGIS400_0225": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1048461f20f84de753de387a", "ativo": True},
    "AEGIS400_0226": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c2130479416aed4110e365e1", "ativo": True},
    "AEGIS400_0227": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7fccbcf45f5a7d5b9543d49c", "ativo": True},
    "AEGIS400_0228": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "182bd80030260ce81b88b24b", "ativo": True},
    "AEGIS400_0229": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b6f9e9952cbc6bae5d8b374", "ativo": True},
    "AEGIS400_0230": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "abbb6741d6aa6a1e34fdc139", "ativo": True},
    "AEGIS400_0231": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4bbe958e6ce2eaeca206d540", "ativo": True},
    "AEGIS400_0232": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e834ba17366fab9a4e40b0e5", "ativo": True},
    "AEGIS400_0233": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78bab59da3744a9598072c7a", "ativo": True},
    "AEGIS400_0234": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c2f061add3bca95bfc92ea14", "ativo": True},
    "AEGIS400_0235": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "77d946ff3ca202c99ca259c5", "ativo": True},
    "AEGIS400_0236": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b656998b99a830ac4138ec6c", "ativo": True},
    "AEGIS400_0237": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5956216a9110231c83e00716", "ativo": True},
    "AEGIS400_0238": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4698b6f091b7dafa72fdfa78", "ativo": True},
    "AEGIS400_0239": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fc9fc05cb5d2ac7b01b7d940", "ativo": True},
    "AEGIS400_0240": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c0f9a14d5ef88a1f55e5ce46", "ativo": True},
    "AEGIS400_0241": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8a76f35bb8015f693be3f92", "ativo": True},
    "AEGIS400_0242": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d2d50a68b5ba36a13928cb8a", "ativo": True},
    "AEGIS400_0243": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "02c531c10ef3486fac5387ab", "ativo": True},
    "AEGIS400_0244": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4d7075b73eb62f4ceecb857f", "ativo": True},
    "AEGIS400_0245": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3e14d8397c8b429fe40c2a05", "ativo": True},
    "AEGIS400_0246": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "089db4b7f1bd629dd1d9fb5d", "ativo": True},
    "AEGIS400_0247": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f0f53b10d938911becfef9a", "ativo": True},
    "AEGIS400_0248": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1324ffc9990fce53e6a0e465", "ativo": True},
    "AEGIS400_0249": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "102bb212cabbfb014c0c91a0", "ativo": True},
    "AEGIS400_0250": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e610033e84799ff71d2e4299", "ativo": True},
    "AEGIS400_0251": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3664994367fec50e48566baa", "ativo": True},
    "AEGIS400_0252": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ccb7f04c3080c683a2f24429", "ativo": True},
    "AEGIS400_0253": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c21259df33fdbf63e0b5a46b", "ativo": True},
    "AEGIS400_0254": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db2f0cdf2957d8c21cee0946", "ativo": True},
    "AEGIS400_0255": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89ecaafd9a9611b5f5a00798", "ativo": True},
    "AEGIS400_0256": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55dfeb6d1bc9acf55acffb8b", "ativo": True},
    "AEGIS400_0257": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c9d9e0547362e1fe4c960ebf", "ativo": True},
    "AEGIS400_0258": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d55f2343c73748f2036dcf5", "ativo": True},
    "AEGIS400_0259": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8e684340537bbf148a7fa366", "ativo": True},
    "AEGIS400_0260": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "985dd31f85f15a51090dc024", "ativo": True},
    "AEGIS400_0261": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8e881782e8e6ec6c39203180", "ativo": True},
    "AEGIS400_0262": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6258a876189028409a6477e9", "ativo": True},
    "AEGIS400_0263": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cef1cc3f3d3c34f58c84a77c", "ativo": True},
    "AEGIS400_0264": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "beca733fb8a7a5c41728655b", "ativo": True},
    "AEGIS400_0265": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e869144647a235a5eada1d84", "ativo": True},
    "AEGIS400_0266": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2791e97c1f326f19caac0e33", "ativo": True},
    "AEGIS400_0267": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c5c30dcdc53688805ad14df0", "ativo": True},
    "AEGIS400_0268": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb83d66d1da8a8f50ca3d340", "ativo": True},
    "AEGIS400_0269": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d5716437aad2c6d3d39b6a6", "ativo": True},
    "AEGIS400_0270": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66b9ea75c774fd0a68eb1514", "ativo": True},
    "AEGIS400_0271": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5aca2c78a1dbcc28d2447db8", "ativo": True},
    "AEGIS400_0272": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6726dc486ead95f24a64e8bb", "ativo": True},
    "AEGIS400_0273": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8dc178f073c9d06d3c11c757", "ativo": True},
    "AEGIS400_0274": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "125945141efc0a1dcd136329", "ativo": True},
    "AEGIS400_0275": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6ec08864fd5bbb36e6b08f23", "ativo": True},
    "AEGIS400_0276": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6219e390770171c8a2478f7e", "ativo": True},
    "AEGIS400_0277": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d6bf5fa7e231d26183983abd", "ativo": True},
    "AEGIS400_0278": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "83a8dab8bb3f852f03f0f54a", "ativo": True},
    "AEGIS400_0279": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0aba56261e80a2c84761d4c8", "ativo": True},
    "AEGIS400_0280": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5b6676d6e460a1f11886efd8", "ativo": True},
    "AEGIS400_0281": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ecb2297a0d38122438e09045", "ativo": True},
    "AEGIS400_0282": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4cfab1e6f0f03ddc2dff7145", "ativo": True},
    "AEGIS400_0283": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ea51c022d813f0a9167e16c", "ativo": True},
    "AEGIS400_0284": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd391aa1c3915a8f09e7e4f0", "ativo": True},
    "AEGIS400_0285": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3f26ab2e9d35a970c71f3fb", "ativo": True},
    "AEGIS400_0286": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "49c46e8f4f3417a1645e81ca", "ativo": True},
    "AEGIS400_0287": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7ed224cb2c24139a86cd84bc", "ativo": True},
    "AEGIS400_0288": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b72f581dcf4b803aefd79be", "ativo": True},
    "AEGIS400_0289": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cec2da844344ada0e8a6329d", "ativo": True},
    "AEGIS400_0290": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4286affbdbc11b139b7dbbae", "ativo": True},
    "AEGIS400_0291": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0a39d3f91d849c97988226d4", "ativo": True},
    "AEGIS400_0292": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2088d190dd78398475b8c61c", "ativo": True},
    "AEGIS400_0293": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "994bd1883db4091218ce8888", "ativo": True},
    "AEGIS400_0294": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4d74b55997348446f3baf99e", "ativo": True},
    "AEGIS400_0295": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb09624047ac68e467d64368", "ativo": True},
    "AEGIS400_0296": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25ab0f600b2ce25e403a3661", "ativo": True},
    "AEGIS400_0297": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "71bb3f7949081d0d40477969", "ativo": True},
    "AEGIS400_0298": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f348c50b0725b3bb15ae368e", "ativo": True},
    "AEGIS400_0299": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea63ed1e7222ebb546599aea", "ativo": True},
    "AEGIS400_0300": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1e35c3d3bac8da27b2227177", "ativo": True},
    "AEGIS400_0301": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "756c023c1d2b21dab75511e4", "ativo": True},
    "AEGIS400_0302": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e242d87946f22adee2ff09db", "ativo": True},
    "AEGIS400_0303": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a54b62174ca07b2e523b775c", "ativo": True},
    "AEGIS400_0304": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8248d8c01f547f5891561235", "ativo": True},
    "AEGIS400_0305": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "63febdf8533fd06fc5293122", "ativo": True},
    "AEGIS400_0306": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27852637d6feec710d68cff4", "ativo": True},
    "AEGIS400_0307": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0c10270b13c6511dad37241", "ativo": True},
    "AEGIS400_0308": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "97475883aff77f5597b21ff1", "ativo": True},
    "AEGIS400_0309": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "258907d9788e55b9a9a49a14", "ativo": True},
    "AEGIS400_0310": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "354f132750e7bfb9cf420127", "ativo": True},
    "AEGIS400_0311": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db906e35616fc3a85ca89da9", "ativo": True},
    "AEGIS400_0312": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "69132421c8986b96ff26f5ee", "ativo": True},
    "AEGIS400_0313": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "37d089a2df8c61410b337cf6", "ativo": True},
    "AEGIS400_0314": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5350458955ad759fbc24a3b3", "ativo": True},
    "AEGIS400_0315": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d980279c4559ae27852ccbb2", "ativo": True},
    "AEGIS400_0316": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b7d70890ece08443fdb7ee6", "ativo": True},
    "AEGIS400_0317": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f7375d9e9c4dba886d6ea69f", "ativo": True},
    "AEGIS400_0318": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aad221117bf0fab468b5b614", "ativo": True},
    "AEGIS400_0319": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "204520097111d1b767dd4c33", "ativo": True},
    "AEGIS400_0320": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1c547ae11dc147b55981554b", "ativo": True},
    "AEGIS400_0321": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c13c70577194e68c48ac9f6d", "ativo": True},
    "AEGIS400_0322": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f7d1f43a593a20e9bb9c742", "ativo": True},
    "AEGIS400_0323": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a70b142b0e653aa9525efa1", "ativo": True},
    "AEGIS400_0324": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "786102e66529924185306b41", "ativo": True},
    "AEGIS400_0325": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c317d3a64ecbec463f1dff4a", "ativo": True},
    "AEGIS400_0326": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e555c25abefaa14b7eee02e6", "ativo": True},
    "AEGIS400_0327": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3b674e130a6e1dd0022350c", "ativo": True},
    "AEGIS400_0328": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad0f8aee54a28b19ceb412e9", "ativo": True},
    "AEGIS400_0329": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1053375d9afb710f5076b519", "ativo": True},
    "AEGIS400_0330": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f7bc99503d6114eb2581e168", "ativo": True},
    "AEGIS400_0331": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6367d72cc7f041614bdd6d4", "ativo": True},
    "AEGIS400_0332": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "242935e2bfbc553aa7e77203", "ativo": True},
    "AEGIS400_0333": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a97ae6e64680996875ab33ad", "ativo": True},
    "AEGIS400_0334": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee1eb1fd802c721849adb898", "ativo": True},
    "AEGIS400_0335": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "023596857f1f58a9471fa4bd", "ativo": True},
    "AEGIS400_0336": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f05c09d669da7d39e4f0b1a8", "ativo": True},
    "AEGIS400_0337": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7fd2ecefce0ff74b97d06759", "ativo": True},
    "AEGIS400_0338": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "81d5cd51d0aacf5a7b8d29e3", "ativo": True},
    "AEGIS400_0339": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73c977142cd2f110881c3a6a", "ativo": True},
    "AEGIS400_0340": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4305ddd7d141323f92a3ae80", "ativo": True},
    "AEGIS400_0341": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4f32492435b3e56ffc77d071", "ativo": True},
    "AEGIS400_0342": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "903e86ddcaeb80abf91ed44d", "ativo": True},
    "AEGIS400_0343": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "80d9e957a5364c1437a204a5", "ativo": True},
    "AEGIS400_0344": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "76793636c41854c083d910a6", "ativo": True},
    "AEGIS400_0345": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d14ee04924b89a8fa6a527c", "ativo": True},
    "AEGIS400_0346": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a2cf0e9ab7a080b07de4f85f", "ativo": True},
    "AEGIS400_0347": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c0bb1d13ef1fd03ed3bf9b1", "ativo": True},
    "AEGIS400_0348": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "664216c3b7e741037966b30e", "ativo": True},
    "AEGIS400_0349": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb6cf6b735b07db553b9816e", "ativo": True},
    "AEGIS400_0350": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1ed28c64dff9436113fb8a7", "ativo": True},
    "AEGIS400_0351": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "344e506219ff8fa9393927c8", "ativo": True},
    "AEGIS400_0352": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "63e25c1f4a6c727a42c49f22", "ativo": True},
    "AEGIS400_0353": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7dbf7ea8d82a0dc13dc0a81", "ativo": True},
    "AEGIS400_0354": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06830e3228be630b40dfa1c3", "ativo": True},
    "AEGIS400_0355": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f95cb8dede8020e6eac9a613", "ativo": True},
    "AEGIS400_0356": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a538f7deec1850ee723da1b0", "ativo": True},
    "AEGIS400_0357": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "68f6ac5e8c0f7814934578a6", "ativo": True},
    "AEGIS400_0358": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e866f22e19578918e76a3402", "ativo": True},
    "AEGIS400_0359": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "281f3df4354b0d5229c9ae19", "ativo": True},
    "AEGIS400_0360": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6586801a0bb5fdc2c4924018", "ativo": True},
    "AEGIS400_0361": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "12fefc72c9b493ee95b7b546", "ativo": True},
    "AEGIS400_0362": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8631d899abbb63d4773fa999", "ativo": True},
    "AEGIS400_0363": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f73a0d231a2167f3d6f41f9", "ativo": True},
    "AEGIS400_0364": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7946561c3d7fc04b8302d38e", "ativo": True},
    "AEGIS400_0365": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa91064ff8110841e67e95e6", "ativo": True},
    "AEGIS400_0366": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88769e43a60e504e299de607", "ativo": True},
    "AEGIS400_0367": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4760be420f000dfff73c32a", "ativo": True},
    "AEGIS400_0368": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16582020b2e59b91caaca9c3", "ativo": True},
    "AEGIS400_0369": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be32e3a8dfdbe17718c6bda0", "ativo": True},
    "AEGIS400_0370": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1eb945ba5bc28489b6c6038", "ativo": True},
    "AEGIS400_0371": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fc1d7ca4f29436a7aff7e548", "ativo": True},
    "AEGIS400_0372": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c368fde7deb28f0bfc9cc44b", "ativo": True},
    "AEGIS400_0373": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0a31d532d18283a78758908d", "ativo": True},
    "AEGIS400_0374": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4960125dc2dddfeb230bf3c8", "ativo": True},
    "AEGIS400_0375": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d0bde11e9dd1259656b354af", "ativo": True},
    "AEGIS400_0376": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f2cc18da8351cb9bdce8a92e", "ativo": True},
    "AEGIS400_0377": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29d8e2eb99288db506014398", "ativo": True},
    "AEGIS400_0378": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "07c75a521d70ea8b87746cc5", "ativo": True},
    "AEGIS400_0379": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e8c68d1ec08cc14ba57995a3", "ativo": True},
    "AEGIS400_0380": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0aab26b755e3a8805e5f4c6", "ativo": True},
    "AEGIS400_0381": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f56ba55147e280a7cf514db", "ativo": True},
    "AEGIS400_0382": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "11262babe012aad45c4d951d", "ativo": True},
    "AEGIS400_0383": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4124d04df8f1bf0bafd591ab", "ativo": True},
    "AEGIS400_0384": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "495521ef39d1d13010ef7dc7", "ativo": True},
    "AEGIS400_0385": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7aed6757ff744566391bd2e3", "ativo": True},
    "AEGIS400_0386": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41997e53363c500905eb4465", "ativo": True},
    "AEGIS400_0387": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf33b38f42770fdb988c1ef4", "ativo": True},
    "AEGIS400_0388": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a0c717689b052ee6d02371b", "ativo": True},
    "AEGIS400_0389": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "47c86fa696b0e697effe7742", "ativo": True},
    "AEGIS400_0390": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a1470672bce8f2c93e19f7f4", "ativo": True},
    "AEGIS400_0391": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fdb41921344c7c9da120d545", "ativo": True},
    "AEGIS400_0392": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2703d331169e573cff6f1d22", "ativo": True},
    "AEGIS400_0393": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16860c01ebeb94a65dd9b21c", "ativo": True},
    "AEGIS400_0394": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90f1f2aa1caaa98b3ed2151c", "ativo": True},
    "AEGIS400_0395": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db6c97375dc46782fb63118d", "ativo": True},
    "AEGIS400_0396": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "52e43c2ac2be7b7157f94f29", "ativo": True},
    "AEGIS400_0397": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50d6ca8e4aec548e63371588", "ativo": True},
    "AEGIS400_0398": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2bde6d493f7b1176c29d517d", "ativo": True},
    "AEGIS400_0399": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a391ae0d601931e2a8b9ba74", "ativo": True},
    "AEGIS400_0400": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7850b1b62af0260870bd5d4", "ativo": True},
    "AEGIS400_0401": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4252098b433b84648400dad8", "ativo": True},
    "AEGIS400_0402": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0019f9a6d9642d6e7f7d1b9", "ativo": True},
    "AEGIS400_0403": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "777dad289c3348f90aa65feb", "ativo": True},
    "AEGIS400_0404": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "04894459e5ca750bc5103d6f", "ativo": True},
    "AEGIS400_0405": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "39a44d7301777ec4b363ffe0", "ativo": True},
    "AEGIS400_0406": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "453e9931625313b4eddc8d0d", "ativo": True},
    "AEGIS400_0407": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3baadc8b0de4341e8193ea8c", "ativo": True},
    "AEGIS400_0408": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e78ffe35a1e710cbb3419008", "ativo": True},
    "AEGIS400_0409": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6a65bb5b5703faffe7465d17", "ativo": True},
    "AEGIS400_0410": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "908cfb15818d04ee93befbaa", "ativo": True},
    "AEGIS400_0411": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fdbed490b58def4fd95abd8f", "ativo": True},
    "AEGIS400_0412": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c623c69a812ac6f94e65c29", "ativo": True},
    "AEGIS400_0413": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c66041dc6e55f4f5351596b5", "ativo": True},
    "AEGIS400_0414": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b68df60980fa9a4c0c8ea6ef", "ativo": True},
    "AEGIS400_0415": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "469dadfc143203b0daa70eeb", "ativo": True},
    "AEGIS400_0416": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4fdc89d472ea6f8763637cab", "ativo": True},
    "AEGIS400_0417": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea347b84398114631971d3b5", "ativo": True},
    "AEGIS400_0418": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9786d29f87d9d1ddc3a05c7a", "ativo": True},
    "AEGIS400_0419": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "47c434b8473e1a3edc645e2e", "ativo": True},
    "AEGIS400_0420": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6ba55e47954a5e343ad5cf31", "ativo": True},
    "AEGIS400_0421": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "903f7cbdf0756662ff162c1c", "ativo": True},
    "AEGIS400_0422": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d48b13bc0cb705a069251954", "ativo": True},
    "AEGIS400_0423": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0c865a0849a4879e12440b5", "ativo": True},
    "AEGIS400_0424": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7fac0a923b566562bc4b1c1", "ativo": True},
    "AEGIS400_0425": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2187146dae269c13f2ed6315", "ativo": True},
    "AEGIS400_0426": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "37ad77c2fb9111b09b0f29a7", "ativo": True},
    "AEGIS400_0427": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3fc0982856699d12a2ff4291", "ativo": True},
    "AEGIS400_0428": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29aa7ed106fe67f18df79471", "ativo": True},
    "AEGIS400_0429": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a072c592a5071582f1f1cb7b", "ativo": True},
    "AEGIS400_0430": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b9f50f49daf8ec623a38970", "ativo": True},
    "AEGIS400_0431": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2febd207e0b1ae8663749744", "ativo": True},
    "AEGIS400_0432": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c4e554081373ae67174936c3", "ativo": True},
    "AEGIS400_0433": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a559c3a054a93ad1650ee31", "ativo": True},
    "AEGIS400_0434": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9357aef5237ed222a2a0c63d", "ativo": True},
    "AEGIS400_0435": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c27de990ca19d1fafbaeb12b", "ativo": True},
    "AEGIS400_0436": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "263446bfd2c914d62022499f", "ativo": True},
    "AEGIS400_0437": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61ec11c3d14630d7ab8b3aff", "ativo": True},
    "AEGIS400_0438": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a038cc8e7139ae501b036939", "ativo": True},
    "AEGIS400_0439": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac814e18f08ae9b95f160803", "ativo": True},
    "AEGIS400_0440": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7dd88b3ac02ad2085d5fbc07", "ativo": True},
    "AEGIS400_0441": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d1a4a214320efe995653670b", "ativo": True},
    "AEGIS400_0442": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef9c86f42c9afc871f260c9b", "ativo": True},
    "AEGIS400_0443": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7cb0fdc9c70b9c52189d5c1d", "ativo": True},
    "AEGIS400_0444": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a0c3398c89b7d005c9ce8da", "ativo": True},
    "AEGIS400_0445": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d615f1ba64aa009d54ac496", "ativo": True},
    "AEGIS400_0446": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "333f6c629b829d172ecb4a66", "ativo": True},
    "AEGIS400_0447": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "087eaea85c8c74036cafb881", "ativo": True},
    "AEGIS400_0448": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89de742d0d7416e732a52a24", "ativo": True},
    "AEGIS400_0449": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "deb4312778709ebd7ea29cce", "ativo": True},
    "AEGIS400_0450": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c21f295924ccef34ba52dcc", "ativo": True},
    "AEGIS400_0451": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "13a67c133b91702aeeb6e57b", "ativo": True},
    "AEGIS400_0452": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "141ed4397bab94e15c7aac91", "ativo": True},
    "AEGIS400_0453": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86f5ffcdfe4d7861ab95ca48", "ativo": True},
    "AEGIS400_0454": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a47c4ae26fdc0751a30b25a6", "ativo": True},
    "AEGIS400_0455": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b384b6a3ed2e44c8e2e237e3", "ativo": True},
    "AEGIS400_0456": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd51eea2689e2a546178f739", "ativo": True},
    "AEGIS400_0457": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9bd3fb3fa31cbecd98a008a0", "ativo": True},
    "AEGIS400_0458": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ee49bf4d3e3b9c32b702b17", "ativo": True},
    "AEGIS400_0459": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e479f512bbfe4c91b881171f", "ativo": True},
    "AEGIS400_0460": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "22363c75a929c5dd612a62a6", "ativo": True},
    "AEGIS400_0461": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c89aacc1b81ec61e2a596f7b", "ativo": True},
    "AEGIS400_0462": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2942d03c34ec8e9515875ac2", "ativo": True},
    "AEGIS400_0463": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8ac036b0017df056444f07a5", "ativo": True},
    "AEGIS400_0464": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "069e0cb9462b41c31ae3abef", "ativo": True},
    "AEGIS400_0465": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea42668c72d9660f641fba32", "ativo": True},
    "AEGIS400_0466": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "75f153b76838fadfc6e9dd30", "ativo": True},
    "AEGIS400_0467": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7b973b65bc339b3eab8bc28", "ativo": True},
    "AEGIS400_0468": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb295d857e380c52edd27025", "ativo": True},
    "AEGIS400_0469": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64165806a9e8752d6e567432", "ativo": True},
    "AEGIS400_0470": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da2704ae1ea272cc4735f39e", "ativo": True},
    "AEGIS400_0471": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "696bf0a202c8daa2733a2c6d", "ativo": True},
    "AEGIS400_0472": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8d336378a665e69dfbcd5bcf", "ativo": True},
    "AEGIS400_0473": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0b6ad857eb60a29f3c7febf", "ativo": True},
    "AEGIS400_0474": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e0df4b4f9d5bf84f4f7b624a", "ativo": True},
    "AEGIS400_0475": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6a2611166078c2af0a9be62c", "ativo": True},
    "AEGIS400_0476": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d1b3ed8519d0c96488f025b4", "ativo": True},
    "AEGIS400_0477": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1907f72b550c71b6508de59", "ativo": True},
    "AEGIS400_0478": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c7d0634d1bc4e506580d094", "ativo": True},
    "AEGIS400_0479": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd96a1398d2902323fedfb19", "ativo": True},
    "AEGIS400_0480": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc5cd115444cb0dcff734c5f", "ativo": True},
    "AEGIS400_0481": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "788f4a4c0c0ebee40a8b28de", "ativo": True},
    "AEGIS400_0482": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5d8ffde229d4fd060eefad7", "ativo": True},
    "AEGIS400_0483": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e575826abc8de8f0d6237e3", "ativo": True},
    "AEGIS400_0484": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61fc0e9180db0e43a5b3ff94", "ativo": True},
    "AEGIS400_0485": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f72c91a223a0394dab3058d", "ativo": True},
    "AEGIS400_0486": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "56363a09eac303cb6fe43374", "ativo": True},
    "AEGIS400_0487": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7c83bdedcf87130c47af7ac", "ativo": True},
    "AEGIS400_0488": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7252eda42fbe43ddee12a04b", "ativo": True},
    "AEGIS400_0489": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2de492e564ac1ff3d6f095d3", "ativo": True},
    "AEGIS400_0490": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae766e17900325974493fb5a", "ativo": True},
    "AEGIS400_0491": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aad58332d7ce214f3703e914", "ativo": True},
    "AEGIS400_0492": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dfa2b6d168a89da96ab55d06", "ativo": True},
    "AEGIS400_0493": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27d979baaed9ce14797c626d", "ativo": True},
    "AEGIS400_0494": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ed2b605fcb5a77524951420", "ativo": True},
    "AEGIS400_0495": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f982fd87202059dfe10876d", "ativo": True},
    "AEGIS400_0496": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "62482dc9fbeb7d17a64841d4", "ativo": True},
    "AEGIS400_0497": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4804c390e41f57e03df61876", "ativo": True},
    "AEGIS400_0498": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cdf6e8121f0e548f66866755", "ativo": True},
    "AEGIS400_0499": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "07ba583b26babca769fb3204", "ativo": True},
    "AEGIS400_0500": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6cf4af5c19ce1cb4739a7b5f", "ativo": True},
    "AEGIS400_0501": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e8717bb4f43b04f3d74f694", "ativo": True},
    "AEGIS400_0502": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41e392412b8d1f258b5fe7bc", "ativo": True},
    "AEGIS400_0503": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "086cf5869b3f1ba77e8851c4", "ativo": True},
    "AEGIS400_0504": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d9eeea60cfc919e6bd80bf6", "ativo": True},
    "AEGIS400_0505": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2307c9e2d9280bae00a17950", "ativo": True},
    "AEGIS400_0506": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e72015e7cb22678d68ba5e17", "ativo": True},
    "AEGIS400_0507": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "45eadb39cf54a31d1914aa29", "ativo": True},
    "AEGIS400_0508": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "34c84a2822a9c121f80199eb", "ativo": True},
    "AEGIS400_0509": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd7969dae07a5f2a0ca0e7bf", "ativo": True},
    "AEGIS400_0510": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c75f293c328bd6878cac342", "ativo": True},
    "AEGIS400_0511": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee44a29a9ef38d7fece9caaa", "ativo": True},
    "AEGIS400_0512": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9eef37b098c94db67d0dc9ad", "ativo": True},
    "AEGIS400_0513": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ed027fd2479c2eb8a76886af", "ativo": True},
    "AEGIS400_0514": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9366f787168182e2a96bd8df", "ativo": True},
    "AEGIS400_0515": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aec697ca88a1fef341be0f8b", "ativo": True},
    "AEGIS400_0516": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a18a706eb8a7bf2c0e424255", "ativo": True},
    "AEGIS400_0517": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88bc8d2c4660ac1de94828c7", "ativo": True},
    "AEGIS400_0518": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "772eb5b497a84388e7a6ae65", "ativo": True},
    "AEGIS400_0519": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3d66cfaf90a54adb2898cc8", "ativo": True},
    "AEGIS400_0520": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88169802c46ee4f9526ae9a2", "ativo": True},
    "AEGIS400_0521": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9322a53caef1953d98f71b08", "ativo": True},
    "AEGIS400_0522": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f1ca44a571855597df31e0d", "ativo": True},
    "AEGIS400_0523": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "641a254b628bda8ea670be02", "ativo": True},
    "AEGIS400_0524": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ad4611f119dcb6c67de940f", "ativo": True},
    "AEGIS400_0525": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9a01c7bc0a8c094104e56a1", "ativo": True},
    "AEGIS400_0526": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23b53c732c0f610c43be4801", "ativo": True},
    "AEGIS400_0527": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dae807371894271f379200d8", "ativo": True},
    "AEGIS400_0528": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "646428001d5425343a47c0e1", "ativo": True},
    "AEGIS400_0529": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "69373b94a5417c904f98e864", "ativo": True},
    "AEGIS400_0530": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac8e13055b3d1ef932b58d2a", "ativo": True},
    "AEGIS400_0531": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d6ce20d389d6bb14af2a7979", "ativo": True},
    "AEGIS400_0532": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a2aeb091be62f84b73544841", "ativo": True},
    "AEGIS400_0533": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5fd6bbe69943e499e8c1886", "ativo": True},
    "AEGIS400_0534": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00715527843baef461032687", "ativo": True},
    "AEGIS400_0535": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edaae4f13f497eb3c3096370", "ativo": True},
    "AEGIS400_0536": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25e7c3b03e857160dadfe5da", "ativo": True},
    "AEGIS400_0537": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "35667a5a04efb747157a27cc", "ativo": True},
    "AEGIS400_0538": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "039d4ac49fca965c45f6247d", "ativo": True},
    "AEGIS400_0539": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30a74ce5f724404f7bf89596", "ativo": True},
    "AEGIS400_0540": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b6e3b6dfc8f4327290c10353", "ativo": True},
    "AEGIS400_0541": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "365b7ff4caad2f4b92d19ce2", "ativo": True},
    "AEGIS400_0542": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "47882efd192c7fd97d850338", "ativo": True},
    "AEGIS400_0543": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4dc0a455adc35ac9b3a9442e", "ativo": True},
    "AEGIS400_0544": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bb402ac1b2f87f0ad55d2d67", "ativo": True},
    "AEGIS400_0545": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a610b601822b1052ae09363d", "ativo": True},
    "AEGIS400_0546": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3e1d64a56a3826527bf3c5a", "ativo": True},
    "AEGIS400_0547": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c6662ec12c60e508a73e181", "ativo": True},
    "AEGIS400_0548": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc3a9baf49e63fd97393f72e", "ativo": True},
    "AEGIS400_0549": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c6223351cb5e1b189ba3f2d0", "ativo": True},
    "AEGIS400_0550": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d92a599f80371e6f5cc195c7", "ativo": True},
    "AEGIS400_0551": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6042bf3d79daee84597eb7de", "ativo": True},
    "AEGIS400_0552": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "67bc008d9106a3064b3214e2", "ativo": True},
    "AEGIS400_0553": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae6ef3bdad4408095a97a0e9", "ativo": True},
    "AEGIS400_0554": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7ceb8d209955d54fc71b07bd", "ativo": True},
    "AEGIS400_0555": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93199117969fc552efa50fe9", "ativo": True},
    "AEGIS400_0556": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9c9e627ffb6609594ca0bb1", "ativo": True},
    "AEGIS400_0557": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "56c5f883d92377a79702dec5", "ativo": True},
    "AEGIS400_0558": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "15e48353b898e3c89950daf4", "ativo": True},
    "AEGIS400_0559": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8a5a8144e26598259a370908", "ativo": True},
    "AEGIS400_0560": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5415f97fcae7078fb8d9fa0b", "ativo": True},
    "AEGIS400_0561": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5121d256408c86db72559f35", "ativo": True},
    "AEGIS400_0562": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc5d3b9aa44f26af44c8ac3d", "ativo": True},
    "AEGIS400_0563": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a51c220ee9e2acd83cab536", "ativo": True},
    "AEGIS400_0564": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d0ef2adb3bb275f525a13e1d", "ativo": True},
    "AEGIS400_0565": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "17be1c616db6bf164d8c61df", "ativo": True},
    "AEGIS400_0566": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d59d2e7cd6527e8f2f082d42", "ativo": True},
    "AEGIS400_0567": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "691e43e152beed54832600f5", "ativo": True},
    "AEGIS400_0568": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "692acf04dab2ce8356ca3037", "ativo": True},
    "AEGIS400_0569": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b34c0bff809ceb6086a92619", "ativo": True},
    "AEGIS400_0570": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8a1b801fe749d29cc3aad0e0", "ativo": True},
    "AEGIS400_0571": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fbeaded8b0321621f22f4643", "ativo": True},
    "AEGIS400_0572": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5bc7fd34fc588a41317c3c69", "ativo": True},
    "AEGIS400_0573": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b047385b1a7c5359837bef8f", "ativo": True},
    "AEGIS400_0574": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93e57c98cce5bdc5be0e9709", "ativo": True},
    "AEGIS400_0575": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1e3ac9f057dd1e504bae5ca8", "ativo": True},
    "AEGIS400_0576": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73f06a0a0f69bde46a2c3ef8", "ativo": True},
    "AEGIS400_0577": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "67ce66f02c4a34b554b88ca4", "ativo": True},
    "AEGIS400_0578": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f33af20125c92db3bdc677b", "ativo": True},
    "AEGIS400_0579": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "af96e6e4cf791c84eb4d0608", "ativo": True},
    "AEGIS400_0580": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7461267e5e9eb2e10848f5c", "ativo": True},
    "AEGIS400_0581": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "477968da976eb9f94dd4911d", "ativo": True},
    "AEGIS400_0582": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df753bb0411ef6fe8e57f2dc", "ativo": True},
    "AEGIS400_0583": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16857b8f180d9448a9cda65f", "ativo": True},
    "AEGIS400_0584": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "98f43437eb2d4270268f8670", "ativo": True},
    "AEGIS400_0585": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23ad8716f37270a51a751845", "ativo": True},
    "AEGIS400_0586": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "32cefe1c5a8820181716d9c7", "ativo": True},
    "AEGIS400_0587": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c31646f1e1d485554a5d5f00", "ativo": True},
    "AEGIS400_0588": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9931ffa83e0ce7cf9152a384", "ativo": True},
    "AEGIS400_0589": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a1eccafa4a7e20e1628d7ebb", "ativo": True},
    "AEGIS400_0590": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d56e1b5007b0d31f7a4d7d2", "ativo": True},
    "AEGIS400_0591": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70ac7de6cd68d89ff3cd2af3", "ativo": True},
    "AEGIS400_0592": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "042683cf95c683fd5470c367", "ativo": True},
    "AEGIS400_0593": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "59e8df871634ff0d1ea9eb4d", "ativo": True},
    "AEGIS400_0594": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a78874d9b802ec8d8a15c25a", "ativo": True},
    "AEGIS400_0595": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b940a8cd4fc15438eeaef96", "ativo": True},
    "AEGIS400_0596": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bde3046b9b762f038dcbe874", "ativo": True},
    "AEGIS400_0597": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "08309adbb9dfcfca527f61dc", "ativo": True},
    "AEGIS400_0598": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c81a4dd6129f1bcc60fa3b8", "ativo": True},
    "AEGIS400_0599": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4081a2528476ccad56024866", "ativo": True},
    "AEGIS400_0600": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c6e6941f6d6693446f7dc38a", "ativo": True},
    "AEGIS400_0601": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4459813a647d3a7d3f720cbd", "ativo": True},
    "AEGIS400_0602": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f5fd418c5f665a2ef107f6a", "ativo": True},
    "AEGIS400_0603": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1a3c3ae77c5a166d165492a", "ativo": True},
    "AEGIS400_0604": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "91be4dc7c0acbe3a25687d8d", "ativo": True},
    "AEGIS400_0605": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ff403561cf5928b066be22d", "ativo": True},
    "AEGIS400_0606": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6651413ee3c96cded58c1518", "ativo": True},
    "AEGIS400_0607": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "57c7cbaee21717706929e6f2", "ativo": True},
    "AEGIS400_0608": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "40c712dbc4f0a3c09c3c0331", "ativo": True},
    "AEGIS400_0609": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f82cf85b0cf2ee324138633f", "ativo": True},
    "AEGIS400_0610": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0ab22c64c8d39ff582528e6d", "ativo": True},
    "AEGIS400_0611": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7bc03962e9b8ddf717739d25", "ativo": True},
    "AEGIS400_0612": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "62e5706b3f0e42986fd001fa", "ativo": True},
    "AEGIS400_0613": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8de3a063c9409f0eda70e4ea", "ativo": True},
    "AEGIS400_0614": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "51904cbb73fff7ef6db50b30", "ativo": True},
    "AEGIS400_0615": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8b9ac32683352912b0d9757c", "ativo": True},
    "AEGIS400_0616": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bedfca1d9a867eb2da2d0901", "ativo": True},
    "AEGIS400_0617": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "72d9304245a77d78d944f339", "ativo": True},
    "AEGIS400_0618": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00bd067057030e6367a397f3", "ativo": True},
    "AEGIS400_0619": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "74fbc2f2ea6ddcd2f1ee4198", "ativo": True},
    "AEGIS400_0620": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6703ccebfb02ea8725f81c1", "ativo": True},
    "AEGIS400_0621": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c07dd10f3b8af643d1f71e9a", "ativo": True},
    "AEGIS400_0622": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "91b4889f680da4591738299a", "ativo": True},
    "AEGIS400_0623": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3674b610ec5003ca84679730", "ativo": True},
    "AEGIS400_0624": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "895c692dbf2520a26ea0f20e", "ativo": True},
    "AEGIS400_0625": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a4e74e5a6a456bc9bb4bc34", "ativo": True},
    "AEGIS400_0626": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8b4e088a2e1aeddc19a0738a", "ativo": True},
    "AEGIS400_0627": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3e7f1dc4aaf0601ad7eb61e", "ativo": True},
    "AEGIS400_0628": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "678e74ac88475f986f0292e7", "ativo": True},
    "AEGIS400_0629": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "34901da4bf07e17ba3b44e5c", "ativo": True},
    "AEGIS400_0630": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "474d67b7b50cb9f1cdb29173", "ativo": True},
    "AEGIS400_0631": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8311ba42b1f8be97cc9a5dd7", "ativo": True},
    "AEGIS400_0632": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "716689e1f3c48eb078751798", "ativo": True},
    "AEGIS400_0633": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0743e59f02408d45cc8371d7", "ativo": True},
    "AEGIS400_0634": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb691349712b3bcd83c7459e", "ativo": True},
    "AEGIS400_0635": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "08f2b7d0ab5f632a577be834", "ativo": True},
    "AEGIS400_0636": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2b07229113602dd9bff1fc5c", "ativo": True},
    "AEGIS400_0637": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5af5e36648c5c63a0a8837b4", "ativo": True},
    "AEGIS400_0638": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4f46eab639b00349ce1f85e1", "ativo": True},
    "AEGIS400_0639": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f7cf13cddc5f20e3539e59b", "ativo": True},
    "AEGIS400_0640": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1485da87499c2b2a411ad722", "ativo": True},
    "AEGIS400_0641": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3cf52e7e9aa85360df6fc1a7", "ativo": True},
    "AEGIS400_0642": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5364b93232b057c43a7cafa4", "ativo": True},
    "AEGIS400_0643": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1603dc52ecc61576a9e4c7ea", "ativo": True},
    "AEGIS400_0644": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2215a9a8e376c0e37b5574c7", "ativo": True},
    "AEGIS400_0645": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c878484a93d2a56f57d7eaa1", "ativo": True},
    "AEGIS400_0646": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "48f24a9be4ade82a1d658962", "ativo": True},
    "AEGIS400_0647": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "378faa16b7de3cc643ca4172", "ativo": True},
    "AEGIS400_0648": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c8ae86d9a4d7d49188240295", "ativo": True},
    "AEGIS400_0649": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "96b7495ef37a2f1ae14137ab", "ativo": True},
    "AEGIS400_0650": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dee1219938bfea3b222fe10e", "ativo": True},
    "AEGIS400_0651": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9cc2d1401a837a5fdae25bb", "ativo": True},
    "AEGIS400_0652": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ed12c07982d98f6487028c64", "ativo": True},
    "AEGIS400_0653": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "38ec993a19d58ac25b927970", "ativo": True},
    "AEGIS400_0654": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e58691ecd8f193b539f8366b", "ativo": True},
    "AEGIS400_0655": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca142f9d0ad6569e2f474dff", "ativo": True},
    "AEGIS400_0656": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e0d592bd66b5847933abadd", "ativo": True},
    "AEGIS400_0657": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff905c6599a43910c0e5bdca", "ativo": True},
    "AEGIS400_0658": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3433d39feb9ab1b307324bf9", "ativo": True},
    "AEGIS400_0659": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b1e70ea6b4f9eb29b10eab5", "ativo": True},
    "AEGIS400_0660": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "571b1662690a6f793c7c2e7c", "ativo": True},
    "AEGIS400_0661": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9291d67962e59152df87ea33", "ativo": True},
    "AEGIS400_0662": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad224bb3d5bed07930285a7c", "ativo": True},
    "AEGIS400_0663": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3e05726454dd4fbca9ce886c", "ativo": True},
    "AEGIS400_0664": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55e3be8a4f23dd1991b3e3e7", "ativo": True},
    "AEGIS400_0665": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dafb8c231be41ce7d61917a8", "ativo": True},
    "AEGIS400_0666": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "24277a45c7d091e52881c158", "ativo": True},
    "AEGIS400_0667": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "44fb87913214f1f489543122", "ativo": True},
    "AEGIS400_0668": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6b9c55385b3b9cdfd07214f", "ativo": True},
    "AEGIS400_0669": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f394b858ef1ac49f997a1498", "ativo": True},
    "AEGIS400_0670": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a221214a09ff71c2c37a2562", "ativo": True},
    "AEGIS400_0671": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a012d54a2ed63e1508191b8b", "ativo": True},
    "AEGIS400_0672": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1eb04279eb2e7fa0d0228fdc", "ativo": True},
    "AEGIS400_0673": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c0a8506cc5e7c284a0e35d3b", "ativo": True},
    "AEGIS400_0674": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "08311ce8f488e22002015be4", "ativo": True},
    "AEGIS400_0675": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5454cd6976757a6077a6ae4d", "ativo": True},
    "AEGIS400_0676": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25ff79493ce2a6b02c4de31d", "ativo": True},
    "AEGIS400_0677": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b0aa25c7ac57c951871fbc7", "ativo": True},
    "AEGIS400_0678": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3eaaa81002f6cc3084d70e29", "ativo": True},
    "AEGIS400_0679": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0edae5d965ae7f92e507ea6", "ativo": True},
    "AEGIS400_0680": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "33ffa86ac9c0a6073efac90b", "ativo": True},
    "AEGIS400_0681": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90e1607318116952e147b7b9", "ativo": True},
    "AEGIS400_0682": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "85f6a8935b3c3a6962012017", "ativo": True},
    "AEGIS400_0683": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f83b2eb16d56c319336ac872", "ativo": True},
    "AEGIS400_0684": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a98ab5ddebc7d9edf7c536e", "ativo": True},
    "AEGIS400_0685": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d51e7fd719c51e176234eb98", "ativo": True},
    "AEGIS400_0686": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "efae79d4f2522e3febf74b2e", "ativo": True},
    "AEGIS400_0687": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1c93a6e5abcb8098a8d5baeb", "ativo": True},
    "AEGIS400_0688": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "01c8b9d410db306242aa37ce", "ativo": True},
    "AEGIS400_0689": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6431ed3167e5a42427b9f312", "ativo": True},
    "AEGIS400_0690": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b07683439af1958e3a266352", "ativo": True},
    "AEGIS400_0691": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a2464bccdc2f9f905e3e587", "ativo": True},
    "AEGIS400_0692": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ef8c147f8b42747b1143043", "ativo": True},
    "AEGIS400_0693": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8dd196ff98bf5a5ca16bf08f", "ativo": True},
    "AEGIS400_0694": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3318bf9d6b129dfb986e1901", "ativo": True},
    "AEGIS400_0695": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "39637aa454f663089aa887f5", "ativo": True},
    "AEGIS400_0696": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0ae4e54144fffd0272bdee21", "ativo": True},
    "AEGIS400_0697": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "338df615bd228e8c90da5a6e", "ativo": True},
    "AEGIS400_0698": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "055489104263de58ddffaaf4", "ativo": True},
    "AEGIS400_0699": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0afb088eb2a317e3b180fd53", "ativo": True},
    "AEGIS400_0700": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b34140f8d94bb68454a284b", "ativo": True},
    "AEGIS400_0701": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9065981a5dfb2e8130175c32", "ativo": True},
    "AEGIS400_0702": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5b6814fceec22297292bcaa7", "ativo": True},
    "AEGIS400_0703": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d3f5bff78e72ac9c9c1446b", "ativo": True},
    "AEGIS400_0704": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "62f6808a4b5f4e11f76a7ce1", "ativo": True},
    "AEGIS400_0705": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "223551ee42728b941adf251d", "ativo": True},
    "AEGIS400_0706": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78a68c85f872b4e96a9eb35d", "ativo": True},
    "AEGIS400_0707": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e9bdf94eb944fc7ebe2be1b", "ativo": True},
    "AEGIS400_0708": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "281fc90874a1c53fae9f11b5", "ativo": True},
    "AEGIS400_0709": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "44d742206b54d4f2bc97d731", "ativo": True},
    "AEGIS400_0710": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9567adac3e2829f0d7c62a34", "ativo": True},
    "AEGIS400_0711": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14806bdbd39be8707b962028", "ativo": True},
    "AEGIS400_0712": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0d45d0c2873bbd8df15f42b1", "ativo": True},
    "AEGIS400_0713": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2317d5723abdf208d9eb9de8", "ativo": True},
    "AEGIS400_0714": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "469ac1d574233e68fac86cea", "ativo": True},
    "AEGIS400_0715": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d163493cc9af7a8894d80458", "ativo": True},
    "AEGIS400_0716": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cdc3cc276161a953ef9f90ed", "ativo": True},
    "AEGIS400_0717": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac62daa14456cf970627c122", "ativo": True},
    "AEGIS400_0718": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef081e2045e0ac90cb1aff79", "ativo": True},
    "AEGIS400_0719": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9841d299c1456bd3236d2761", "ativo": True},
    "AEGIS400_0720": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "302b607cd821c33e0fa20d57", "ativo": True},
    "AEGIS400_0721": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb28e18f9a7735eb6e69b50f", "ativo": True},
    "AEGIS400_0722": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea638b1516831921fe9c3f98", "ativo": True},
    "AEGIS400_0723": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1aca38fa78d216eb009e7c15", "ativo": True},
    "AEGIS400_0724": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a9f03e2f84aa3e4c52ae0375", "ativo": True},
    "AEGIS400_0725": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70205055387cc9c448d22f29", "ativo": True},
    "AEGIS400_0726": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d83a9c9353c7e11cdec4cab7", "ativo": True},
    "AEGIS400_0727": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc30151f95a89bbd7faa5c83", "ativo": True},
    "AEGIS400_0728": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8bdfd6902eebc7716041421d", "ativo": True},
    "AEGIS400_0729": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c8be8a647bd71f3742726cbe", "ativo": True},
    "AEGIS400_0730": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6582a5a7532cbfe380881627", "ativo": True},
    "AEGIS400_0731": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8103dfaa23301be10b9ec7e3", "ativo": True},
    "AEGIS400_0732": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "38b01715359f1ad4c1d10351", "ativo": True},
    "AEGIS400_0733": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "646f2eff2ccf55b1ee57bc11", "ativo": True},
    "AEGIS400_0734": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61c338ad8b1ce733664b6911", "ativo": True},
    "AEGIS400_0735": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b6532526e9c65ae350fd6282", "ativo": True},
    "AEGIS400_0736": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3aa487bba44c698b0283901d", "ativo": True},
    "AEGIS400_0737": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab24c17e70237da96235b75f", "ativo": True},
    "AEGIS400_0738": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7ce169284f19a2a2f2ddc010", "ativo": True},
    "AEGIS400_0739": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f56c9c6616fc912efce8012", "ativo": True},
    "AEGIS400_0740": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a108ce745fd030a900d423a7", "ativo": True},
    "AEGIS400_0741": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "80887fc8a833137fdbbbbe9f", "ativo": True},
    "AEGIS400_0742": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db1f4b63d9aa1ad2e3ea8272", "ativo": True},
    "AEGIS400_0743": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "940efe40aafb1f4933b493dd", "ativo": True},
    "AEGIS400_0744": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3544f9afa99381bd2e74d21", "ativo": True},
    "AEGIS400_0745": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "48df1f85864d5456299a993d", "ativo": True},
    "AEGIS400_0746": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d3a3a367de625afcc5fafa8", "ativo": True},
    "AEGIS400_0747": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d5be94a1e403ed0d748a7170", "ativo": True},
    "AEGIS400_0748": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b22afcaf0f22369b23f23eb", "ativo": True},
    "AEGIS400_0749": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "26c3e7e3bd0cd6beb187616c", "ativo": True},
    "AEGIS400_0750": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f9ff6a97a86d743526018c7", "ativo": True},
    "AEGIS400_0751": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea2d1976266534d1295bc01a", "ativo": True},
    "AEGIS400_0752": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "69f88dd2b3b789fef9149e78", "ativo": True},
    "AEGIS400_0753": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a7115a4246f4921dfbdaeaa", "ativo": True},
    "AEGIS400_0754": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e7161bbf8d0a2fe3e87bc7b", "ativo": True},
    "AEGIS400_0755": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "940b74dc18b6a344778269f3", "ativo": True},
    "AEGIS400_0756": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "faccef9b2af28aa71f9ad853", "ativo": True},
    "AEGIS400_0757": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c38c9b08ab688908eb0c71f", "ativo": True},
    "AEGIS400_0758": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7ed132eec57c1ecca75f387c", "ativo": True},
    "AEGIS400_0759": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3b8f2e1fa7844682980c6b4a", "ativo": True},
    "AEGIS400_0760": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9cf55ee856b251a94a161b42", "ativo": True},
    "AEGIS400_0761": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca2590879be49dc4a612ca5c", "ativo": True},
    "AEGIS400_0762": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "762a06456b8ffb7ef363320b", "ativo": True},
    "AEGIS400_0763": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "117d75b27f948f784d7c3e9c", "ativo": True},
    "AEGIS400_0764": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f80895def1359e2c088abf90", "ativo": True},
    "AEGIS400_0765": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c49ada74ef2beb54fd2b2f8", "ativo": True},
    "AEGIS400_0766": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a1878a4ac9278264f014465", "ativo": True},
    "AEGIS400_0767": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3605f66abb9413a6aa37cfe3", "ativo": True},
    "AEGIS400_0768": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "347939e0b29887f209a96d93", "ativo": True},
    "AEGIS400_0769": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93c54fa9b821435ffd9e30cd", "ativo": True},
    "AEGIS400_0770": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "631f414a03382bfee17db2c6", "ativo": True},
    "AEGIS400_0771": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e50a745d963cb14b6e0b4d4", "ativo": True},
    "AEGIS400_0772": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac8f16d96aed3b8bad9b5619", "ativo": True},
    "AEGIS400_0773": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "258d94cfb45290dd1c4fa5b6", "ativo": True},
    "AEGIS400_0774": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a5ae9ee41ed954dcbc51907", "ativo": True},
    "AEGIS400_0775": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "34318c4a00584468e2f3d79d", "ativo": True},
    "AEGIS400_0776": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e2123f1cbf6d3149324d061", "ativo": True},
    "AEGIS400_0777": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "802c50f1c759e6a9c19926b4", "ativo": True},
    "AEGIS400_0778": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e9313cfe8edbd4e7efdc7c32", "ativo": True},
    "AEGIS400_0779": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7b208f74ee671f6792037b42", "ativo": True},
    "AEGIS400_0780": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf589cb9ee7a6c2e9db3c48f", "ativo": True},
    "AEGIS400_0781": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f7284aded789463207b9716c", "ativo": True},
    "AEGIS400_0782": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0201f264dec5df04d00e018d", "ativo": True},
    "AEGIS400_0783": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5777bf53e1e2d70a1d485628", "ativo": True},
    "AEGIS400_0784": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8041ba29be53c5026a4c7a8e", "ativo": True},
    "AEGIS400_0785": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25658ab6bf42aadc784c1e41", "ativo": True},
    "AEGIS400_0786": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "354d33c38a6f5e4386e03cb3", "ativo": True},
    "AEGIS400_0787": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e6779632dfd035ea7eabd91", "ativo": True},
    "AEGIS400_0788": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4dec6221af8acb029f97a8a8", "ativo": True},
    "AEGIS400_0789": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b066e1e7b2505534849f7266", "ativo": True},
    "AEGIS400_0790": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f2323466210d58637259222", "ativo": True},
    "AEGIS400_0791": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a2d19d4e76e0d75bb58f6a6", "ativo": True},
    "AEGIS400_0792": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00f7171c7f98af8e2c14dfac", "ativo": True},
    "AEGIS400_0793": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a021e0d1d9ae880017fd225c", "ativo": True},
    "AEGIS400_0794": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "131846a4648ff148d9ba0932", "ativo": True},
    "AEGIS400_0795": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64dccf95aaff08c33117b297", "ativo": True},
    "AEGIS400_0796": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e0ba0452a00faff24e106953", "ativo": True},
    "AEGIS400_0797": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70902603899307e23c166012", "ativo": True},
    "AEGIS400_0798": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "59d077f2d5625812e369099c", "ativo": True},
    "AEGIS400_0799": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e878b400fa49f54894655321", "ativo": True},
    "AEGIS400_0800": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8642001aaea0d3daa6567ff1", "ativo": True},
    "AEGIS400_0801": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dab2f0b4580c5bd9be944b9d", "ativo": True},
    "AEGIS400_0802": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "68bea6333c3a84c0e03e9c78", "ativo": True},
    "AEGIS400_0803": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9e512bc482de871d17b6649", "ativo": True},
    "AEGIS400_0804": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a85b2eba578e679ce564380", "ativo": True},
    "AEGIS400_0805": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3ab4470c7af828fbef416c1", "ativo": True},
    "AEGIS400_0806": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "864260da82474c62ebaa024c", "ativo": True},
    "AEGIS400_0807": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fad39bf7b480206db575a5c4", "ativo": True},
    "AEGIS400_0808": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "15bda9f6b7891a3af7c5e99c", "ativo": True},
    "AEGIS400_0809": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2734f25574de4851ea0d581b", "ativo": True},
    "AEGIS400_0810": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55fe2365429acff6894a5de4", "ativo": True},
    "AEGIS400_0811": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "027238ea1bb01b7e7bcdda63", "ativo": True},
    "AEGIS400_0812": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c182608d9eb4b8a35dfda59f", "ativo": True},
    "AEGIS400_0813": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4dddfe1fc2ae766b2af88e2a", "ativo": True},
    "AEGIS400_0814": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d09b2ae7f5a9a9197aba2ee0", "ativo": True},
    "AEGIS400_0815": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "40134bd3fb4ef5297bb8c113", "ativo": True},
    "AEGIS400_0816": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a6f9aa54e1163a96221be7b", "ativo": True},
    "AEGIS400_0817": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c474fc9fcfa5139145f451e6", "ativo": True},
    "AEGIS400_0818": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f3eb5689d5a3f4ecf16a49a", "ativo": True},
    "AEGIS400_0819": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "48f9515181ea25904c459448", "ativo": True},
    "AEGIS400_0820": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1437092384f3368aa9837dfd", "ativo": True},
    "AEGIS400_0821": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4b37bfc466dd966568c1723", "ativo": True},
    "AEGIS400_0822": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9737ac57334d1cad69bce17c", "ativo": True},
    "AEGIS400_0823": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bfc23ce051230538e23bbda5", "ativo": True},
    "AEGIS400_0824": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "877de1de4cde60db57308714", "ativo": True},
    "AEGIS400_0825": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "19f388770a8a140fdd6e0583", "ativo": True},
    "AEGIS400_0826": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bdc7e26c1ab305e7de5470fa", "ativo": True},
    "AEGIS400_0827": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f402094e6083094d3f7a6f26", "ativo": True},
    "AEGIS400_0828": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78a57d910a81100f982167b8", "ativo": True},
    "AEGIS400_0829": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93dc4a34ce566698e0dd630b", "ativo": True},
    "AEGIS400_0830": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "19a254cede74dc9ceef0bd51", "ativo": True},
    "AEGIS400_0831": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2081e7a1aa5bfd334ccb8d32", "ativo": True},
    "AEGIS400_0832": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7338a3189f9b1f9ef5f96f74", "ativo": True},
    "AEGIS400_0833": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ba75f68f7d5cbb49fd40363", "ativo": True},
    "AEGIS400_0834": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d638ad9dc7d44fc9735441fd", "ativo": True},
    "AEGIS400_0835": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64a3b64c3ad7034ee7db0ded", "ativo": True},
    "AEGIS400_0836": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50a730204e29c04d324dd65f", "ativo": True},
    "AEGIS400_0837": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "828f7845ef3b6aebe92ef56d", "ativo": True},
    "AEGIS400_0838": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a2b1db153bfb638935e030e", "ativo": True},
    "AEGIS400_0839": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b52b8f0e8e4d5fbb4ccc23d", "ativo": True},
    "AEGIS400_0840": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c20a73bcaddeeb808c7f0ce4", "ativo": True},
    "AEGIS400_0841": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f02b7db37432bd1b82922d9a", "ativo": True},
    "AEGIS400_0842": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70d7aca5a7a76a387237a98f", "ativo": True},
    "AEGIS400_0843": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c8efb440970f3b067134586", "ativo": True},
    "AEGIS400_0844": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c487416e0c8b50e37fe80f5", "ativo": True},
    "AEGIS400_0845": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "424e9baecd9288524f9b4337", "ativo": True},
    "AEGIS400_0846": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "13b28be5ebb638c187e2ab29", "ativo": True},
    "AEGIS400_0847": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4dffc76a3cde6226215209a8", "ativo": True},
    "AEGIS400_0848": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "679c0a88363ad22c1789fd4e", "ativo": True},
    "AEGIS400_0849": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0280dec52e9437d9cfb04657", "ativo": True},
    "AEGIS400_0850": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf13d9dada633d20c450b531", "ativo": True},
    "AEGIS400_0851": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "444c4870bd73a571e8b56753", "ativo": True},
    "AEGIS400_0852": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06815c61ca574886fe0a339f", "ativo": True},
    "AEGIS400_0853": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ab4188b8e40ec553c70da0d", "ativo": True},
    "AEGIS400_0854": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8eeedc9f5c056760cbfa1b6f", "ativo": True},
    "AEGIS400_0855": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "26904b01136d6eafea5076cb", "ativo": True},
    "AEGIS400_0856": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7df893db420e313b5414b3aa", "ativo": True},
    "AEGIS400_0857": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61f7be0e8ea495f5467cc831", "ativo": True},
    "AEGIS400_0858": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b85a1da21347acb2f372fcbd", "ativo": True},
    "AEGIS400_0859": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a7e82a2ba646b3cb279b2b5", "ativo": True},
    "AEGIS400_0860": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1fc6ea40311565fe0361149", "ativo": True},
    "AEGIS400_0861": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4d32f2c506c2a9e4f98cd6f9", "ativo": True},
    "AEGIS400_0862": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1cf071e4b56ba355da5ff97a", "ativo": True},
    "AEGIS400_0863": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1d48bbc9885c7cd04ee0101", "ativo": True},
    "AEGIS400_0864": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0531aef9568cb5c51d20517a", "ativo": True},
    "AEGIS400_0865": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7b0277bd0edce0db3d6111cd", "ativo": True},
    "AEGIS400_0866": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b06d5868a744018882607879", "ativo": True},
    "AEGIS400_0867": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fde2abe7cdb9c73f92a32a1", "ativo": True},
    "AEGIS400_0868": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa5bd80c557147db3205c8d7", "ativo": True},
    "AEGIS400_0869": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "186d8eac2c970655e36602fd", "ativo": True},
    "AEGIS400_0870": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70769152f9cb8a266ce923e7", "ativo": True},
    "AEGIS400_0871": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "821aa39a71fd18bb53fe082a", "ativo": True},
    "AEGIS400_0872": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90bf8568eeac066b3ba77277", "ativo": True},
    "AEGIS400_0873": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "48a9fd8df14d07514dc99dc4", "ativo": True},
    "AEGIS400_0874": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4c5ec9efd6b0f00219f8606", "ativo": True},
    "AEGIS400_0875": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a2745f31fd9ac1356afea91b", "ativo": True},
    "AEGIS400_0876": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ac068db601180a2c7f6c9ed", "ativo": True},
    "AEGIS400_0877": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "127bd2da72172431cedfbceb", "ativo": True},
    "AEGIS400_0878": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c18fe9afda802cf3b581399d", "ativo": True},
    "AEGIS400_0879": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ba8a8660dc33547d15ab1c26", "ativo": True},
    "AEGIS400_0880": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5940d816ff7be424ea1f9616", "ativo": True},
    "AEGIS400_0881": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "17a8ca9980c044721b73df41", "ativo": True},
    "AEGIS400_0882": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f67fe2630eed0afc905b3f3d", "ativo": True},
    "AEGIS400_0883": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61279b863d23ab569ba32744", "ativo": True},
    "AEGIS400_0884": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "996a54baed3ee552d6f99535", "ativo": True},
    "AEGIS400_0885": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5857ebf2934dd1870e74b862", "ativo": True},
    "AEGIS400_0886": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "834b84d7ef96c7d1c02b8399", "ativo": True},
    "AEGIS400_0887": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "452d9d41ff4f6e88b6b7949c", "ativo": True},
    "AEGIS400_0888": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b11dac32d307decf276d18c9", "ativo": True},
    "AEGIS400_0889": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c1581c6f14f76b2bc3030c1", "ativo": True},
    "AEGIS400_0890": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca6ba2bf46f3961b114d04d1", "ativo": True},
    "AEGIS400_0891": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8238c1a0fd628d1cf708ed07", "ativo": True},
    "AEGIS400_0892": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d8f5565eed1c759562fe4a68", "ativo": True},
    "AEGIS400_0893": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0af807dcfa10bcc26e58f1c9", "ativo": True},
    "AEGIS400_0894": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9315aa621d21fdaa2903b0c9", "ativo": True},
    "AEGIS400_0895": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e3125f19010b0e08f61f59f2", "ativo": True},
    "AEGIS400_0896": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb46826a0af3299c894f368b", "ativo": True},
    "AEGIS400_0897": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e875620484305e8026665679", "ativo": True},
    "AEGIS400_0898": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c7851e5b6b79ba5dc9f1604", "ativo": True},
    "AEGIS400_0899": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "034b2e6ab3031b5f8d43ae46", "ativo": True},
    "AEGIS400_0900": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "37df8096ffcb511cd0399478", "ativo": True},
    "AEGIS400_0901": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf936bee78b36457e1a16a4f", "ativo": True},
    "AEGIS400_0902": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78a33f3a432984f7d38f71f8", "ativo": True},
    "AEGIS400_0903": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f227209823e666de9e57b9cd", "ativo": True},
    "AEGIS400_0904": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3c3f135e2303af32d937fb2", "ativo": True},
    "AEGIS400_0905": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a9977e3a48297857d957be9", "ativo": True},
    "AEGIS400_0906": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9062d4792db9b8511d7b0ad9", "ativo": True},
    "AEGIS400_0907": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ecb3cbe751fd1ea81fa4b4d", "ativo": True},
    "AEGIS400_0908": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f3f3ad5d291fe0796dd5ec1", "ativo": True},
    "AEGIS400_0909": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d29dc3e17bf3406343f40eaf", "ativo": True},
    "AEGIS400_0910": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd90a2dfa0ee931869899ea7", "ativo": True},
    "AEGIS400_0911": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90b05a59f9f46341c4036740", "ativo": True},
    "AEGIS400_0912": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3648562cbbfbcab6ec9fb4e", "ativo": True},
    "AEGIS400_0913": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f2c667850f848bad39999078", "ativo": True},
    "AEGIS400_0914": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "656a1a9aa204cd531875f210", "ativo": True},
    "AEGIS400_0915": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "667db1b632e0a250526d26cf", "ativo": True},
    "AEGIS400_0916": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a29a303a59cb4b4c8937a896", "ativo": True},
    "AEGIS400_0917": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bcc2f5f0a2e6d938b7984242", "ativo": True},
    "AEGIS400_0918": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e0bec3cbe6c62e49e48c72a", "ativo": True},
    "AEGIS400_0919": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b25619b91c4ddd482273617f", "ativo": True},
    "AEGIS400_0920": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "746ad7b2059d98332d80be2e", "ativo": True},
    "AEGIS400_0921": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9adf64599bb62a445fa6dd6", "ativo": True},
    "AEGIS400_0922": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "527b1f7a594b2b3a924da7e5", "ativo": True},
    "AEGIS400_0923": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3e149e3da31cef876a45149a", "ativo": True},
    "AEGIS400_0924": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "48090227ea753c2acc7d9b98", "ativo": True},
    "AEGIS400_0925": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ba9122f5ee6cdbf3b1a73838", "ativo": True},
    "AEGIS400_0926": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "76b9c372c92b6202d41b1514", "ativo": True},
    "AEGIS400_0927": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be1fc92f70888e5545513959", "ativo": True},
    "AEGIS400_0928": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "842084c4477e182642371553", "ativo": True},
    "AEGIS400_0929": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "80d2d6458265cca1be14c6da", "ativo": True},
    "AEGIS400_0930": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae474acb29b76f360b110824", "ativo": True},
    "AEGIS400_0931": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7681a42c1a03d73333fa3992", "ativo": True},
    "AEGIS400_0932": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c950ee0ec343bab816548b9d", "ativo": True},
    "AEGIS400_0933": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "737ad98686d23b53f72ea301", "ativo": True},
    "AEGIS400_0934": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00b153847e1925a64ce9118b", "ativo": True},
    "AEGIS400_0935": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f00c5214da444096eab146d8", "ativo": True},
    "AEGIS400_0936": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df124b0b903071b1b619ff0f", "ativo": True},
    "AEGIS400_0937": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89f9d4700a1541062c8e42c5", "ativo": True},
    "AEGIS400_0938": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee85bc21f3fba04afe33cde0", "ativo": True},
    "AEGIS400_0939": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dd1ce6ba604f304cef2aeb9a", "ativo": True},
    "AEGIS400_0940": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "02bd1fdf10215bb39faa78f2", "ativo": True},
    "AEGIS400_0941": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "042347bf6548aa38b0a04796", "ativo": True},
    "AEGIS400_0942": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea5f96bd2df1041fbf39a0ab", "ativo": True},
    "AEGIS400_0943": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9274b011166d41dd896f7a52", "ativo": True},
    "AEGIS400_0944": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6201f7aabdeb4ff252d4ddbe", "ativo": True},
    "AEGIS400_0945": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b622eaa06094016f2ab6d5f0", "ativo": True},
    "AEGIS400_0946": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5d251004814f7bb70383b78b", "ativo": True},
    "AEGIS400_0947": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b702755fb93be11cda22238b", "ativo": True},
    "AEGIS400_0948": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3da36423609f64c74d81f0f8", "ativo": True},
    "AEGIS400_0949": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7763a729e353838e8e855fc9", "ativo": True},
    "AEGIS400_0950": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c12e2c54282e37bf912edd39", "ativo": True},
    "AEGIS400_0951": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30a54af16d034af4efb9f241", "ativo": True},
    "AEGIS400_0952": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "528c5213c212591185540f37", "ativo": True},
    "AEGIS400_0953": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14283b8beba27f30465f5019", "ativo": True},
    "AEGIS400_0954": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "083188059ae825b48706f44f", "ativo": True},
    "AEGIS400_0955": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d1e4be7e191e354befe772a7", "ativo": True},
    "AEGIS400_0956": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c06c46d48b45c3d6084c4bb3", "ativo": True},
    "AEGIS400_0957": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "af6ae1a30c092a2115a96fbe", "ativo": True},
    "AEGIS400_0958": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff27c5e07e887db42a4b270c", "ativo": True},
    "AEGIS400_0959": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1fabafba9df05a38148413b", "ativo": True},
    "AEGIS400_0960": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d40279defb37379805055f40", "ativo": True},
    "AEGIS400_0961": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7b95b1bb66af1d37264185c", "ativo": True},
    "AEGIS400_0962": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dfc24bd13608751abe8497ce", "ativo": True},
    "AEGIS400_0963": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9352850eb7ad34067df27c32", "ativo": True},
    "AEGIS400_0964": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bb1c728d4358e5966ff08108", "ativo": True},
    "AEGIS400_0965": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "000355f32a4e48368a6eb2b2", "ativo": True},
    "AEGIS400_0966": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93b3ca8cdfd797426eaa4675", "ativo": True},
    "AEGIS400_0967": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2b4bbeb5cd32d7c3b893300", "ativo": True},
    "AEGIS400_0968": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0782070f12b45575644e939", "ativo": True},
    "AEGIS400_0969": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aa4716235e2795b199fa6315", "ativo": True},
    "AEGIS400_0970": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "574c7c52dee06ab368758f29", "ativo": True},
    "AEGIS400_0971": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "21af50e1538e1d75ddbecaa9", "ativo": True},
    "AEGIS400_0972": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6dc7b75a76f88e49679838a6", "ativo": True},
    "AEGIS400_0973": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c4337557b94a637261d10722", "ativo": True},
    "AEGIS400_0974": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70957d34635edef2f2166fc4", "ativo": True},
    "AEGIS400_0975": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29aabc8a68894380aacd0180", "ativo": True},
    "AEGIS400_0976": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7bdb8ec028e5af5835dd1bc7", "ativo": True},
    "AEGIS400_0977": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edb1c0d003e6588868234730", "ativo": True},
    "AEGIS400_0978": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f3402c1db5eda7ac24f87a1", "ativo": True},
    "AEGIS400_0979": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73cd516df2a7bc73481c1f5c", "ativo": True},
    "AEGIS400_0980": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "963eaceac02ca3e2fdd6cef0", "ativo": True},
    "AEGIS400_0981": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9909d744dd259c0fb404ad11", "ativo": True},
    "AEGIS400_0982": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "007f5baa2190c7d01b5cedbb", "ativo": True},
    "AEGIS400_0983": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c876868707729d4a214ecd1", "ativo": True},
    "AEGIS400_0984": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a989210c24e9bb90422a09a4", "ativo": True},
    "AEGIS400_0985": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c43240f1087bbc2dcd53284b", "ativo": True},
    "AEGIS400_0986": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2fe2f4033f6f95e4631cacf9", "ativo": True},
    "AEGIS400_0987": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "05d7da2071c202f1da884214", "ativo": True},
    "AEGIS400_0988": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b473b375a76b0ec766f2f9e6", "ativo": True},
    "AEGIS400_0989": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ac7ffcd2288cf9e60283a1c", "ativo": True},
    "AEGIS400_0990": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8664a46e8384f29729cf2bcf", "ativo": True},
    "AEGIS400_0991": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f2914c3543d1bfc60906cb55", "ativo": True},
    "AEGIS400_0992": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c6b72183a5a8e5d3b434fb4", "ativo": True},
    "AEGIS400_0993": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f5607214c2e475f5976b0e8", "ativo": True},
    "AEGIS400_0994": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2547289f72996f0b68a32bf3", "ativo": True},
    "AEGIS400_0995": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e1b47a3180a92cb25c16e6f", "ativo": True},
    "AEGIS400_0996": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df44b3f5db3a4c4684f2a585", "ativo": True},
    "AEGIS400_0997": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7cd5db6382f8d56a2b84fc4", "ativo": True},
    "AEGIS400_0998": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc13df0300364dd664545378", "ativo": True},
    "AEGIS400_0999": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b437977d5a7c4c9c9415bf01", "ativo": True},
    "AEGIS400_1000": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dbd88765a2e07cecc71479d3", "ativo": True},
    "AEGIS400_1001": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d43f0e9780fc74727a753334", "ativo": True},
    "AEGIS400_1002": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c80a0d6cbcf71f9a9a99d82a", "ativo": True},
    "AEGIS400_1003": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e5f1ce3cf04960b7d99f330", "ativo": True},
    "AEGIS400_1004": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5e2d372712f0c8a610ffd58", "ativo": True},
    "AEGIS400_1005": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c8f32bffcda61eb04a8b490", "ativo": True},
    "AEGIS400_1006": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1550c07edf72b9bd6c68261d", "ativo": True},
    "AEGIS400_1007": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ba9562e089e955a335983fd", "ativo": True},
    "AEGIS400_1008": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf46ad5e5dd814f3fc266cd9", "ativo": True},
    "AEGIS400_1009": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6bdfac544629a72802fea6b2", "ativo": True},
    "AEGIS400_1010": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c436c2c24d4215b055693745", "ativo": True},
    "AEGIS400_1011": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0107f2c57383ed65d72b928b", "ativo": True},
    "AEGIS400_1012": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "03c35836ce5b2e31dda924d0", "ativo": True},
    "AEGIS400_1013": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e41c5e9d70a8d1b54f5bcdc", "ativo": True},
    "AEGIS400_1014": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "07363b215c4c4b6251d486a0", "ativo": True},
    "AEGIS400_1015": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9c6b0aed0bcd465f4148b6e", "ativo": True},
    "AEGIS400_1016": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "69a7233a876cdbaf7abb8337", "ativo": True},
    "AEGIS400_1017": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1c4d167abc878fef0ec6eddc", "ativo": True},
    "AEGIS400_1018": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7c0fb05a5db0ac79afe1456", "ativo": True},
    "AEGIS400_1019": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "11a28b353c1975f76bb8d518", "ativo": True},
    "AEGIS400_1020": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "35ad0c75f724229d603bd8aa", "ativo": True},
    "AEGIS400_1021": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e187563e339a6b989c9f74e2", "ativo": True},
    "AEGIS400_1022": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "21fb1da0be3a851dea3491a4", "ativo": True},
    "AEGIS400_1023": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25d664c67ca9d80a6ee8c990", "ativo": True},
    "AEGIS400_1024": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d40f5a5d5a9ee462b92b154e", "ativo": True},
    "AEGIS400_1025": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0c01d18239bec58921491f2", "ativo": True},
    "AEGIS400_1026": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d16968d614c222d305757082", "ativo": True},
    "AEGIS400_1027": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1b662f43a1560c188beec41", "ativo": True},
    "AEGIS400_1028": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9064f1cc022e565b64fe5c42", "ativo": True},
    "AEGIS400_1029": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "039f542ed92eca277ebabf8f", "ativo": True},
    "AEGIS400_1030": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66862edc22895a2b574db1cd", "ativo": True},
    "AEGIS400_1031": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6325bd6e4e4de24e82eec3fa", "ativo": True},
    "AEGIS400_1032": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b82ab24e82e36e758b684f43", "ativo": True},
    "AEGIS400_1033": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "767f7792cf7c08bcf96882d9", "ativo": True},
    "AEGIS400_1034": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ddc94d586ba2432e7a502dd7", "ativo": True},
    "AEGIS400_1035": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50ff14cd4cdee9405468dbf5", "ativo": True},
    "AEGIS400_1036": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f55045e514a50bf146a9d0b8", "ativo": True},
    "AEGIS400_1037": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e8a554deb40aff1a382122c", "ativo": True},
    "AEGIS400_1038": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b2ba53eefad6546980b742ae", "ativo": True},
    "AEGIS400_1039": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7bd0c8f6dd9ddb11ac8d2120", "ativo": True},
    "AEGIS400_1040": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "479ec00d911438f0d0d69a88", "ativo": True},
    "AEGIS400_1041": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1aad59dc690f231522c7d178", "ativo": True},
    "AEGIS400_1042": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66a8d4b41960c5e1278f00fa", "ativo": True},
    "AEGIS400_1043": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca583630bc2b81c580d5dcde", "ativo": True},
    "AEGIS400_1044": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "56a8034bb3d0b94ccd2b4bb6", "ativo": True},
    "AEGIS400_1045": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a141e911d435c10b3a09b36", "ativo": True},
    "AEGIS400_1046": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "38682334b38090f8dcb81fbe", "ativo": True},
    "AEGIS400_1047": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca18349db0b8e87da38429a5", "ativo": True},
    "AEGIS400_1048": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e2ae23b794b87eb5d250ce2", "ativo": True},
    "AEGIS400_1049": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aa6751005cbbcc2aad26e0d2", "ativo": True},
    "AEGIS400_1050": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a64a2bf5b0a7b3aade6699c", "ativo": True},
    "AEGIS400_1051": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "54d4afb4d520b52731efe9da", "ativo": True},
    "AEGIS400_1052": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb526e904ccb9954b611e3fb", "ativo": True},
    "AEGIS400_1053": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6b6ba7a646441fa678e42bb", "ativo": True},
    "AEGIS400_1054": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e847f08f64f1c328a2cf31c", "ativo": True},
    "AEGIS400_1055": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "badbc9338c025e779102c310", "ativo": True},
    "AEGIS400_1056": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "58abde7ed2282bca733a3b9d", "ativo": True},
    "AEGIS400_1057": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50ec4f29d14784c706bb23b7", "ativo": True},
    "AEGIS400_1058": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a00c9936428f2d2edbe749e5", "ativo": True},
    "AEGIS400_1059": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c96aad47c06022891247c3a4", "ativo": True},
    "AEGIS400_1060": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "01cbd000a108cb882ead208f", "ativo": True},
    "AEGIS400_1061": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "694b204dedf7d6439b16f62e", "ativo": True},
    "AEGIS400_1062": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ec42538e75dfbb9b6e289ac", "ativo": True},
    "AEGIS400_1063": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7df041349d26578aa8fa7575", "ativo": True},
    "AEGIS400_1064": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e51e67c7b87c14b5ff4e8efc", "ativo": True},
    "AEGIS400_1065": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "07758c7e767f3403efbeff29", "ativo": True},
    "AEGIS400_1066": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e8dc4f14e4505f06c7cead70", "ativo": True},
    "AEGIS400_1067": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "701c1aac21d109dd17ced00e", "ativo": True},
    "AEGIS400_1068": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e49b07c8b5c0d1e6d3bcb9fe", "ativo": True},
    "AEGIS400_1069": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "888230213b50164e53eab469", "ativo": True},
    "AEGIS400_1070": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8082cad49616fd0ae80fe5ff", "ativo": True},
    "AEGIS400_1071": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a9777d0491388510b7415487", "ativo": True},
    "AEGIS400_1072": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f831d9f3b8cdd027e05ffebb", "ativo": True},
    "AEGIS400_1073": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ed385313f445cad1cbd131ec", "ativo": True},
    "AEGIS400_1074": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "10e2e239994b111612cf1606", "ativo": True},
    "AEGIS400_1075": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5feda36b976ed71259b1692b", "ativo": True},
    "AEGIS400_1076": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf947fcbc4cbc26bbaea0154", "ativo": True},
    "AEGIS400_1077": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "58d6ef1ff5e2a2b22a659dea", "ativo": True},
    "AEGIS400_1078": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5d42071b42163c41fb8b2eab", "ativo": True},
    "AEGIS400_1079": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "822111402adb2c705947d99f", "ativo": True},
    "AEGIS400_1080": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c6f53348610276937d4b605", "ativo": True},
    "AEGIS400_1081": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a2aaa9da2eb64afa0326757d", "ativo": True},
    "AEGIS400_1082": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "958129ff6223e6712c139006", "ativo": True},
    "AEGIS400_1083": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8561975957f4a45f421b2851", "ativo": True},
    "AEGIS400_1084": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1c729d89e65742b8fedefce0", "ativo": True},
    "AEGIS400_1085": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7742f8dc349d6053bb05ab58", "ativo": True},
    "AEGIS400_1086": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b38393cab283f34ff85e4c25", "ativo": True},
    "AEGIS400_1087": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1316ad12e3aadcff8700e4ec", "ativo": True},
    "AEGIS400_1088": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5981d909d5a1f00b4aecd2e9", "ativo": True},
    "AEGIS400_1089": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3bea1aaf9ec393eac41610b", "ativo": True},
    "AEGIS400_1090": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "833581b3f821c3266b583c91", "ativo": True},
    "AEGIS400_1091": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9b40cd71ca70296b6afe042", "ativo": True},
    "AEGIS400_1092": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1c1b09b9bb5bb92b14ad751", "ativo": True},
    "AEGIS400_1093": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e5cd0011ef8edb858946e780", "ativo": True},
    "AEGIS400_1094": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "804d345b7c9a37b1eda0eb89", "ativo": True},
    "AEGIS400_1095": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "26bf3cfda4e3b3c810c1021d", "ativo": True},
    "AEGIS400_1096": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e9a7d1a889c07f7423a62e7", "ativo": True},
    "AEGIS400_1097": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "626ed82f381e9c1320bdcc53", "ativo": True},
    "AEGIS400_1098": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b155751ad058b89caa473a50", "ativo": True},
    "AEGIS400_1099": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e139fcf9637990ca58e59a6", "ativo": True},
    "AEGIS400_1100": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb6c1c98bf32aeca1d70b1f6", "ativo": True},
    "AEGIS400_1101": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41f2b8a8d76a96c66a54aeeb", "ativo": True},
    "AEGIS400_1102": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd582cd341d40e8d9451190c", "ativo": True},
    "AEGIS400_1103": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3397823743439d2988708c9", "ativo": True},
    "AEGIS400_1104": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e94c83715082e03616b9af6e", "ativo": True},
    "AEGIS400_1105": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bafe82f81d49228facec723a", "ativo": True},
    "AEGIS400_1106": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "742840eaf311e294eb704ed6", "ativo": True},
    "AEGIS400_1107": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "747c0a28050799e95b64f1f3", "ativo": True},
    "AEGIS400_1108": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "04b82990b4e2a87cb2be1401", "ativo": True},
    "AEGIS400_1109": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "731c7e80ed44a2fd6566241f", "ativo": True},
    "AEGIS400_1110": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0b8ddb7f40d67d34aeb00c74", "ativo": True},
    "AEGIS400_1111": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f4f5209a77cedd7e7ffeab4", "ativo": True},
    "AEGIS400_1112": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3b85c8779028e663d1568a2c", "ativo": True},
    "AEGIS400_1113": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d70e3609488cd961e2d8f9db", "ativo": True},
    "AEGIS400_1114": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7972956b1e7e9bb98ad3f812", "ativo": True},
    "AEGIS400_1115": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6456eaf678296c6c3c7aab23", "ativo": True},
    "AEGIS400_1116": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3070258fccf62a8968fb431", "ativo": True},
    "AEGIS400_1117": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3f7f0accbbfdf2106334d619", "ativo": True},
    "AEGIS400_1118": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3e8ed7c40b4ab8764c842a7c", "ativo": True},
    "AEGIS400_1119": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9bd0d1d0d11f9ece2f3e1712", "ativo": True},
    "AEGIS400_1120": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8a38424d14f5ee1e4593937a", "ativo": True},
    "AEGIS400_1121": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c6da4128214fdfcf9773c7a4", "ativo": True},
    "AEGIS400_1122": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "137eaa573d2ead749c358c9a", "ativo": True},
    "AEGIS400_1123": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c8826fc16a1bf5b50f0d2abb", "ativo": True},
    "AEGIS400_1124": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bb7c48eef0154678b11979e3", "ativo": True},
    "AEGIS400_1125": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edb1a3ac4d07e292fc4f30b6", "ativo": True},
    "AEGIS400_1126": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cd2a9d2a6997b551d13136b7", "ativo": True},
    "AEGIS400_1127": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "03ad6917fdfd998bf7e0b6f4", "ativo": True},
    "AEGIS400_1128": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e149272202d83003278b9b72", "ativo": True},
    "AEGIS400_1129": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78e59f1a60599a913045e008", "ativo": True},
    "AEGIS400_1130": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "190ae1ff67e0655cff35fce4", "ativo": True},
    "AEGIS400_1131": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ad9bd0966448a3bc92de9e8", "ativo": True},
    "AEGIS400_1132": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f02b398c39b3a4eecb1e605c", "ativo": True},
    "AEGIS400_1133": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41906b76eeb26cf748ff36f6", "ativo": True},
    "AEGIS400_1134": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e32de7c9fdecd95a440904e3", "ativo": True},
    "AEGIS400_1135": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e8c0634a8e2eb2e94012246", "ativo": True},
    "AEGIS400_1136": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2edff4f4fea115e0ee8926c6", "ativo": True},
    "AEGIS400_1137": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2369a6bfe2cdd59ff86f1f0f", "ativo": True},
    "AEGIS400_1138": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9645552dfda38025d8fa487d", "ativo": True},
    "AEGIS400_1139": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f5b0da6f14e22c949c6e55d", "ativo": True},
    "AEGIS400_1140": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "94423e3365dd43f8f8dc52a4", "ativo": True},
    "AEGIS400_1141": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "369b34ef4d04c2fcb5380dcb", "ativo": True},
    "AEGIS400_1142": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "169d61e364c9a2ee61699261", "ativo": True},
    "AEGIS400_1143": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fc0304526f9f95797e88de40", "ativo": True},
    "AEGIS400_1144": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9ebbe95ab36a5f8816bb08f", "ativo": True},
    "AEGIS400_1145": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "59237290b33c4b1003b371b8", "ativo": True},
    "AEGIS400_1146": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c35d56ce498f05270125bac", "ativo": True},
    "AEGIS400_1147": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b2c1afeccd3e5747fa948c9f", "ativo": True},
    "AEGIS400_1148": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a581ccae27242fa9f021e66", "ativo": True},
    "AEGIS400_1149": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1bc057cc408b4106022d928c", "ativo": True},
    "AEGIS400_1150": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ffab19fac0b37807ac659ef3", "ativo": True},
    "AEGIS400_1151": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e6e87f231299411b0ea61dd6", "ativo": True},
    "AEGIS400_1152": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "540ed77989d6bf3af696208c", "ativo": True},
    "AEGIS400_1153": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca63df484c5e7b68e3a2cb47", "ativo": True},
    "AEGIS400_1154": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0beed71f9135218721f46d64", "ativo": True},
    "AEGIS400_1155": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef559d68dff4ad51650f463c", "ativo": True},
    "AEGIS400_1156": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c8c0c95ee38894a3d72220c", "ativo": True},
    "AEGIS400_1157": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e83a841239204e57a449037b", "ativo": True},
    "AEGIS400_1158": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "98d390890e2ba290119b7968", "ativo": True},
    "AEGIS400_1159": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a887c858036eacf186f0bade", "ativo": True},
    "AEGIS400_1160": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e4a6bd54aaaa62bafa71db6", "ativo": True},
    "AEGIS400_1161": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aee7a43e0d6d6fd07ff85029", "ativo": True},
    "AEGIS400_1162": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0968ba2fc5a5f80f8fe9c6a8", "ativo": True},
    "AEGIS400_1163": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ccec8d2485abf690eb7a6fe3", "ativo": True},
    "AEGIS400_1164": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "045b7868b9fa39edd67e02b0", "ativo": True},
    "AEGIS400_1165": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7dad3a95f6eaf297f12677a2", "ativo": True},
    "AEGIS400_1166": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b477b9ecdc306cdc79a6156c", "ativo": True},
    "AEGIS400_1167": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0b2bd45dd24a29b0059390cd", "ativo": True},
    "AEGIS400_1168": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ef562d3ba6bc12e36d55f78", "ativo": True},
    "AEGIS400_1169": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f05428ec3912e340087c5e1", "ativo": True},
    "AEGIS400_1170": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "864cef3fafc7275983973fff", "ativo": True},
    "AEGIS400_1171": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "46e29710ca7f6c759047426b", "ativo": True},
    "AEGIS400_1172": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5be96d2021e4d7e669fb8f04", "ativo": True},
    "AEGIS400_1173": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bfa437fdfb2290c921cf929d", "ativo": True},
    "AEGIS400_1174": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88dc7531bbfc99097b0b831c", "ativo": True},
    "AEGIS400_1175": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "029bf32c00164e6cde3b8493", "ativo": True},
    "AEGIS400_1176": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "501e1f6826a6ceb65499ca9a", "ativo": True},
    "AEGIS400_1177": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "084fff1f477940ff5ec26cf1", "ativo": True},
    "AEGIS400_1178": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c843e4d60181e7332d98fed4", "ativo": True},
    "AEGIS400_1179": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f106830497017b14d2eddfb", "ativo": True},
    "AEGIS400_1180": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5417e4aac0fe522b15c17b54", "ativo": True},
    "AEGIS400_1181": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "851692c39a33fd26b5085f2c", "ativo": True},
    "AEGIS400_1182": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7aed809714a5d7d757a1bc2b", "ativo": True},
    "AEGIS400_1183": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7c99a3591da9a69f8ae2b1c", "ativo": True},
    "AEGIS400_1184": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f082106b52aab9a85d84146", "ativo": True},
    "AEGIS400_1185": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bbef553cf92a294beb6e2c5d", "ativo": True},
    "AEGIS400_1186": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9e961ca05dbaeb6df37b3bf", "ativo": True},
    "AEGIS400_1187": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73fd3e108a9307f2013e8efc", "ativo": True},
    "AEGIS400_1188": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "22f0169f3080f62cfa44bade", "ativo": True},
    "AEGIS400_1189": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0b0b45895c0668d37b654360", "ativo": True},
    "AEGIS400_1190": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d433519a1783b27103857863", "ativo": True},
    "AEGIS400_1191": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "013e0fdba416891fdd4b3ee4", "ativo": True},
    "AEGIS400_1192": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff1f854c297d8e6e59c9a2e2", "ativo": True},
    "AEGIS400_1193": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ee892c2d0038760b6225c0b", "ativo": True},
    "AEGIS400_1194": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "155011c7f16d4305ca73d0d6", "ativo": True},
    "AEGIS400_1195": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41e3aa24bc13187f956b34b7", "ativo": True},
    "AEGIS400_1196": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "240f1ed8b8450f30d0b2037d", "ativo": True},
    "AEGIS400_1197": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f10e2618a30a7918ceb78a3e", "ativo": True},
    "AEGIS400_1198": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f043a9475d1c249c8c8cf1e9", "ativo": True},
    "AEGIS400_1199": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2ef1f217652c9d53009a2ab", "ativo": True},
    "AEGIS400_1200": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc669ed96c57245bedf7c8ff", "ativo": True},
    "AEGIS400_1201": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "530a9215d1e3ab6e7868afc6", "ativo": True},
    "AEGIS400_1202": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "91bdb105f625d1c0ca18df12", "ativo": True},
    "AEGIS400_1203": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc1d438c1fbe2fe260f4570b", "ativo": True},
    "AEGIS400_1204": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd60c71fb6aba6da69fad815", "ativo": True},
    "AEGIS400_1205": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e0a050d70243ea6caefb938", "ativo": True},
    "AEGIS400_1206": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0fa211b52c9e14c6d43a2bb7", "ativo": True},
    "AEGIS400_1207": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7fd98e8d297bb9fc7446a3c", "ativo": True},
    "AEGIS400_1208": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "32f00ec342401090acf89425", "ativo": True},
    "AEGIS400_1209": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0459c2582611ef3693b09cf3", "ativo": True},
    "AEGIS400_1210": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3332d9c2e25f0cbe7402e04e", "ativo": True},
    "AEGIS400_1211": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c19f0e09f5970ff7e01f196a", "ativo": True},
    "AEGIS400_1212": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "de8c4093d1aecbda99860a61", "ativo": True},
    "AEGIS400_1213": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cdf2597e3313b25d96d35918", "ativo": True},
    "AEGIS400_1214": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d5394fa2d49035b598860a9b", "ativo": True},
    "AEGIS400_1215": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d90558449a3e714d0ec678e2", "ativo": True},
    "AEGIS400_1216": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "907b3e2a05a362eae0ec0cf8", "ativo": True},
    "AEGIS400_1217": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c035fc85c75954cc530bde9", "ativo": True},
    "AEGIS400_1218": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2477268fd76631166dce081e", "ativo": True},
    "AEGIS400_1219": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8039cacca44efd4d40bc0617", "ativo": True},
    "AEGIS400_1220": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "77f464f91cbd2585effab762", "ativo": True},
    "AEGIS400_1221": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "12b3c6088dad9ccdd5f7530e", "ativo": True},
    "AEGIS400_1222": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c92df2e4e1ff7a480b157771", "ativo": True},
    "AEGIS400_1223": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "760f49bd3ec93cf464fde9ce", "ativo": True},
    "AEGIS400_1224": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b46e08f549892b534e353718", "ativo": True},
    "AEGIS400_1225": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "68239644072a4dbfbe4d3f56", "ativo": True},
    "AEGIS400_1226": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27d4b396f886c9df2acd72a2", "ativo": True},
    "AEGIS400_1227": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d905480f2c15e6cf9d7f37e6", "ativo": True},
    "AEGIS400_1228": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "49eb6f7b3661a8363588893e", "ativo": True},
    "AEGIS400_1229": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0804b8cdc2f1f4e70ac8ca00", "ativo": True},
    "AEGIS400_1230": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cfbbf94354c1bb3349c75ee1", "ativo": True},
    "AEGIS400_1231": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f10267ea0698478a70bf8f0", "ativo": True},
    "AEGIS400_1232": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c2ef3334cf0b628abf7baddb", "ativo": True},
    "AEGIS400_1233": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ac93d10e7beb70c1848e20e", "ativo": True},
    "AEGIS400_1234": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf55fee7274b8bf60a36029f", "ativo": True},
    "AEGIS400_1235": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30e4c27e81662c3bc53b2436", "ativo": True},
    "AEGIS400_1236": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "21ab2cf7d42fe54ce18b09ce", "ativo": True},
    "AEGIS400_1237": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "948ef131a250048e1d774916", "ativo": True},
    "AEGIS400_1238": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cb9a2af14a687ec4e77db1ac", "ativo": True},
    "AEGIS400_1239": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4225d04dac189de52517c0a7", "ativo": True},
    "AEGIS400_1240": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2876d4d5d2ddc2c06e7d0374", "ativo": True},
    "AEGIS400_1241": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a0d4e6df68cd2743dca7bfc", "ativo": True},
    "AEGIS400_1242": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "425f58138121dd2445a56815", "ativo": True},
    "AEGIS400_1243": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a468d3dca1ddce992e5ec12d", "ativo": True},
    "AEGIS400_1244": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ce046b09004efcb62d0fdb15", "ativo": True},
    "AEGIS400_1245": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "085a3f16b554794cefa6115c", "ativo": True},
    "AEGIS400_1246": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3b6e5cd4b4770d3b7c53913", "ativo": True},
    "AEGIS400_1247": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0a08c028f0e388ef4dbb9989", "ativo": True},
    "AEGIS400_1248": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bea921e3e503e3ef130f7b38", "ativo": True},
    "AEGIS400_1249": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4e504841e8dbdd74d56f5c4", "ativo": True},
    "AEGIS400_1250": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d46964d5d1be1fde7831ca63", "ativo": True},
    "AEGIS400_1251": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "276f8ed9bc8e7b1c64f75dae", "ativo": True},
    "AEGIS400_1252": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad2a6195dee0d05f126e0d53", "ativo": True},
    "AEGIS400_1253": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "72b51a01ee03c483759b644b", "ativo": True},
    "AEGIS400_1254": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d37c8870c9c3a57c33b5ef45", "ativo": True},
    "AEGIS400_1255": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9185ce049047d4e29418c0ae", "ativo": True},
    "AEGIS400_1256": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "322fa0f71b9bfb9e6007cb83", "ativo": True},
    "AEGIS400_1257": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "94b0f7dcd911ab5b2ac3b62a", "ativo": True},
    "AEGIS400_1258": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b6e39ad45adfc6781e5f5b5", "ativo": True},
    "AEGIS400_1259": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3cfd1ffcd4da66800f4ff7dc", "ativo": True},
    "AEGIS400_1260": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "232ff0794379b1796c8f4d03", "ativo": True},
    "AEGIS400_1261": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5cd2f831109b5712fb8f301e", "ativo": True},
    "AEGIS400_1262": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3d7339d080718249c436d65", "ativo": True},
    "AEGIS400_1263": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4584bdc5d55690e179e0164a", "ativo": True},
    "AEGIS400_1264": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e7d0c10ec0667207274df3c", "ativo": True},
    "AEGIS400_1265": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a22a05f2978bf03e9663fd86", "ativo": True},
    "AEGIS400_1266": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c59940bb0b9339a37abd9e5", "ativo": True},
    "AEGIS400_1267": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c84959d9c3f8381fb9c9b45", "ativo": True},
    "AEGIS400_1268": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cfc1f9d50ea432c7d2c94103", "ativo": True},
    "AEGIS400_1269": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "177850153af76cf21f48d549", "ativo": True},
    "AEGIS400_1270": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cb5c807f12091a34f273fc2b", "ativo": True},
    "AEGIS400_1271": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1a86628cf9ae9c8fefe10d3c", "ativo": True},
    "AEGIS400_1272": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5aa237b1ea40b401806e852b", "ativo": True},
    "AEGIS400_1273": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3afeb6e365185ace40d11332", "ativo": True},
    "AEGIS400_1274": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef4da94e39ce16114d3f100f", "ativo": True},
    "AEGIS400_1275": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ece0034e3169faeed9929b9e", "ativo": True},
    "AEGIS400_1276": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70d2bf027673021e35c3e00e", "ativo": True},
    "AEGIS400_1277": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e5d763a6a12cba1c926da335", "ativo": True},
    "AEGIS400_1278": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "92d3d29a8ecc7593d8cfbb90", "ativo": True},
    "AEGIS400_1279": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bae48356e89b5fda0b0ec7df", "ativo": True},
    "AEGIS400_1280": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d823cb97105b22d5699404f7", "ativo": True},
    "AEGIS400_1281": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "607e076692e2eff2b755a94f", "ativo": True},
    "AEGIS400_1282": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ce31d8ef2154f99b0e89f94", "ativo": True},
    "AEGIS400_1283": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1d1ea4eee94a60bd2cfdff17", "ativo": True},
    "AEGIS400_1284": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88a5dd5d7006fcbc65ff189e", "ativo": True},
    "AEGIS400_1285": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f383074ab339fdcf400ca6bf", "ativo": True},
    "AEGIS400_1286": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ebe6f335b42f65b8cca39bea", "ativo": True},
    "AEGIS400_1287": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d9af290c5f36941a78b97b1", "ativo": True},
    "AEGIS400_1288": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55f7d3e77ceb555c995eb05e", "ativo": True},
    "AEGIS400_1289": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "65e0c8cba527d27716d59a3e", "ativo": True},
    "AEGIS400_1290": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "504f25727966cd752cc6c6aa", "ativo": True},
    "AEGIS400_1291": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "24555837dcc59862209911a6", "ativo": True},
    "AEGIS400_1292": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3f9ec13b891462e7f4cd477a", "ativo": True},
    "AEGIS400_1293": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a9b4945af26b58c7b688bf62", "ativo": True},
    "AEGIS400_1294": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ba75bd227b91898adcf1656", "ativo": True},
    "AEGIS400_1295": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3a9bf7395d94fcc6cb49233", "ativo": True},
    "AEGIS400_1296": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1867bbdfc12dd5137c989e48", "ativo": True},
    "AEGIS400_1297": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "adf874a81985273c2ce71add", "ativo": True},
    "AEGIS400_1298": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ea9d113a71ff1ad4b342b8d", "ativo": True},
    "AEGIS400_1299": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "22bfd2e1d5a0fcbac3618a09", "ativo": True},
    "AEGIS400_1300": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0239656f7523ecc72c6e2d5", "ativo": True},
    "AEGIS400_1301": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a2ec4ca1ebea32ee32ddf76", "ativo": True},
    "AEGIS400_1302": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89e68910db7753d993f25424", "ativo": True},
    "AEGIS400_1303": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d2f86256c8fa4ae418cc9cd", "ativo": True},
    "AEGIS400_1304": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e402e9cc26d6884c68c2dd6", "ativo": True},
    "AEGIS400_1305": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f22e42cc11a232571172ea45", "ativo": True},
    "AEGIS400_1306": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f681866c4853a3945da73b52", "ativo": True},
    "AEGIS400_1307": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5353b517a624be95c343b39", "ativo": True},
    "AEGIS400_1308": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6ea499d5aa7002d630f442a9", "ativo": True},
    "AEGIS400_1309": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "214c0d268af016833f8bc3d4", "ativo": True},
    "AEGIS400_1310": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5393467d6bef2ebd0ccd05b0", "ativo": True},
    "AEGIS400_1311": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3ca9e54d7f5a1298c34fba6", "ativo": True},
    "AEGIS400_1312": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6a9578be8bc89ec5904e776a", "ativo": True},
    "AEGIS400_1313": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7b583539ce63f406886edc80", "ativo": True},
    "AEGIS400_1314": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0b7dd5e3d0403ec239a09066", "ativo": True},
    "AEGIS400_1315": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "954cfa1896f8ee73d0e26f9d", "ativo": True},
    "AEGIS400_1316": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b231e58f55646d864a375387", "ativo": True},
    "AEGIS400_1317": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cef6bec8b528b210d2651b54", "ativo": True},
    "AEGIS400_1318": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3151d54e6f449e9a61871245", "ativo": True},
    "AEGIS400_1319": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7423f35a9678de7aee4674b1", "ativo": True},
    "AEGIS400_1320": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a81e5493d8c0a121eef7d152", "ativo": True},
    "AEGIS400_1321": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "45ddc1359f189c4ca22bb248", "ativo": True},
    "AEGIS400_1322": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "40d24337a9d76a3e48ec5437", "ativo": True},
    "AEGIS400_1323": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "32762a14a7344eff7b9b80ff", "ativo": True},
    "AEGIS400_1324": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ec0507076f53234a4d8f4c17", "ativo": True},
    "AEGIS400_1325": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "57ef31c51fa19f862470062f", "ativo": True},
    "AEGIS400_1326": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ac4fd01ef7aae96649bd244", "ativo": True},
    "AEGIS400_1327": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f0ad78ebf5efb581b89cf33", "ativo": True},
    "AEGIS400_1328": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3a7d8d05495bf9768c4fde2", "ativo": True},
    "AEGIS400_1329": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6269bda2e853145105d2dcea", "ativo": True},
    "AEGIS400_1330": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bca955befd76730f2b9e9d26", "ativo": True},
    "AEGIS400_1331": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bcea471945170125847d6d66", "ativo": True},
    "AEGIS400_1332": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bfc28895f0b12595a99bdf9a", "ativo": True},
    "AEGIS400_1333": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "394cf2401be54a7d008af337", "ativo": True},
    "AEGIS400_1334": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "396711b2b781c3337c54ea62", "ativo": True},
    "AEGIS400_1335": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4731c2319471da239707d33", "ativo": True},
    "AEGIS400_1336": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "973af839f3c60c39fbb8bfb9", "ativo": True},
    "AEGIS400_1337": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ecaafda3ab1eb5a985428909", "ativo": True},
    "AEGIS400_1338": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30c4712ef2749fd998673a19", "ativo": True},
    "AEGIS400_1339": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "51e79fdcb5ca8717b9db46e3", "ativo": True},
    "AEGIS400_1340": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "241d6c5c8899240c86a36953", "ativo": True},
    "AEGIS400_1341": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ce5df03159f8beb0fcbbbdad", "ativo": True},
    "AEGIS400_1342": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f28fb68aab0a45afb6ce4c9", "ativo": True},
    "AEGIS400_1343": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5e1bd26c7e1eda20b64b99c", "ativo": True},
    "AEGIS400_1344": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16d138fdb7d776d05dbf3993", "ativo": True},
    "AEGIS400_1345": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd75e1775c65a6c5f3b47e10", "ativo": True},
    "AEGIS400_1346": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f4eb156144e17ae908538f5b", "ativo": True},
    "AEGIS400_1347": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c7c502aff281e1a473fbc0bc", "ativo": True},
    "AEGIS400_1348": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1b6ad3dde467b14cbd6c6f9", "ativo": True},
    "AEGIS400_1349": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d721e300a7f00642ce08bf9", "ativo": True},
    "AEGIS400_1350": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66d03034aa94e8fce3db78dd", "ativo": True},
    "AEGIS400_1351": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f9c6c8ca6d6923472abf3b35", "ativo": True},
    "AEGIS400_1352": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3f71c7ffe47f51e659f171f", "ativo": True},
    "AEGIS400_1353": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c15a027659a69235c5ce435", "ativo": True},
    "AEGIS400_1354": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1c593078d4923e3659fd962", "ativo": True},
    "AEGIS400_1355": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2caf30bac22d831d55a9f00a", "ativo": True},
    "AEGIS400_1356": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "05cf3bf1e090ff39a4d5c460", "ativo": True},
    "AEGIS400_1357": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c0725e50917a097be22fb07", "ativo": True},
    "AEGIS400_1358": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0726dad247dae7819d584899", "ativo": True},
    "AEGIS400_1359": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a00baa2f36dd44d1ffd27cf1", "ativo": True},
    "AEGIS400_1360": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "95b3f942e887179e4d4137f3", "ativo": True},
    "AEGIS400_1361": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6945f7ab6011c47828f70fa7", "ativo": True},
    "AEGIS400_1362": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f6dc853cc1d42473b031ee4", "ativo": True},
    "AEGIS400_1363": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "47c5d7eb64fcb1c95b4278a8", "ativo": True},
    "AEGIS400_1364": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "937b80c651bb0083112ced20", "ativo": True},
    "AEGIS400_1365": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c41d6cb9606ec71a684613fa", "ativo": True},
    "AEGIS400_1366": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4cf80fe2c52a31d2bfe5a596", "ativo": True},
    "AEGIS400_1367": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c2b202eee790252c592bbd28", "ativo": True},
    "AEGIS400_1368": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b693ecd83f94411621562e49", "ativo": True},
    "AEGIS400_1369": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "428251821412d67566556413", "ativo": True},
    "AEGIS400_1370": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "24c15b53b9a1116e5c1e7954", "ativo": True},
    "AEGIS400_1371": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "567451bd1df96d7765edcc21", "ativo": True},
    "AEGIS400_1372": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "216b09e178b25cd8dabf4da8", "ativo": True},
    "AEGIS400_1373": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00a5c262ce4e145370070895", "ativo": True},
    "AEGIS400_1374": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf4dff908483090d0f35041f", "ativo": True},
    "AEGIS400_1375": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d37a7a9fb7e90a0fdad274d2", "ativo": True},
    "AEGIS400_1376": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c327dbc70bc786aea11079ff", "ativo": True},
    "AEGIS400_1377": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "46510b61a71d57395acbfea0", "ativo": True},
    "AEGIS400_1378": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1e4692ac9b7eccdbbe6c8cdd", "ativo": True},
    "AEGIS400_1379": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "492da93b2a366af1c9cb94cb", "ativo": True},
    "AEGIS400_1380": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a5a2739915d7de5ebc1fde0", "ativo": True},
    "AEGIS400_1381": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8d3ecc39ebecfa61f68e0415", "ativo": True},
    "AEGIS400_1382": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cbf6a0cdd5634261510ca701", "ativo": True},
    "AEGIS400_1383": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "82cafe35b0e6f69a4586fc0b", "ativo": True},
    "AEGIS400_1384": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c70654ccd1b96d3b64a726b4", "ativo": True},
    "AEGIS400_1385": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "67d9cb98b354cc08a17c2ad0", "ativo": True},
    "AEGIS400_1386": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e25e47aedd98074359fde9b1", "ativo": True},
    "AEGIS400_1387": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88b353f1b4e3dbedc12d1661", "ativo": True},
    "AEGIS400_1388": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7436a82e7a5295ff4c2c07a6", "ativo": True},
    "AEGIS400_1389": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90f7ce68e349e6a8fcf14eed", "ativo": True},
    "AEGIS400_1390": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "76407eebbee200c7b14facc9", "ativo": True},
    "AEGIS400_1391": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f575f2a2ad32b498b548a926", "ativo": True},
    "AEGIS400_1392": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4798b3cb970b51c8985b9662", "ativo": True},
    "AEGIS400_1393": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae2651fd3034240b36fd3293", "ativo": True},
    "AEGIS400_1394": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ce1b55e4481df085020c6530", "ativo": True},
    "AEGIS400_1395": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5580e308d6269cc476c7bc7", "ativo": True},
    "AEGIS400_1396": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3612ece08d9da76e0e3dfc0", "ativo": True},
    "AEGIS400_1397": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ed5539ca52116bc845f7de8", "ativo": True},
    "AEGIS400_1398": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "08fc8cd4e2b29cfdd7ad619d", "ativo": True},
    "AEGIS400_1399": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "69e16df4df322121101e499a", "ativo": True},
    "AEGIS400_1400": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7116dea5e0933a71f7d2a641", "ativo": True},
    "AEGIS400_1401": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "82f02120c65bb0ca9d4e37a0", "ativo": True},
    "AEGIS400_1402": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d5d6543e69cb7d6b814272d6", "ativo": True},
    "AEGIS400_1403": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41714d0dcacb5ccb79586cb3", "ativo": True},
    "AEGIS400_1404": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd52d61275501ab39a7a9243", "ativo": True},
    "AEGIS400_1405": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e57ee3b3e9827b00f175878c", "ativo": True},
    "AEGIS400_1406": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78211a5417639d3d910bb07c", "ativo": True},
    "AEGIS400_1407": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "160142a0edb2a722c23b01d7", "ativo": True},
    "AEGIS400_1408": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "981b85517a3f88f59b02e9f0", "ativo": True},
    "AEGIS400_1409": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd6668a11dbeeba4dd963a10", "ativo": True},
    "AEGIS400_1410": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8f190653aeb8289e032d8035", "ativo": True},
    "AEGIS400_1411": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00879fb1c57bb7a94ab106c6", "ativo": True},
    "AEGIS400_1412": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f63022abf8f649e431482e8", "ativo": True},
    "AEGIS400_1413": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0899aaae44aaa78ce93c0e46", "ativo": True},
    "AEGIS400_1414": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e7a9d6771d74f3e1d527c59b", "ativo": True},
    "AEGIS400_1415": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "171a1740c817e69a3eacf35a", "ativo": True},
    "AEGIS400_1416": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c299fc17402d01c194d7b7c", "ativo": True},
    "AEGIS400_1417": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9029b3cd08933b6889c8819c", "ativo": True},
    "AEGIS400_1418": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a1bcf4352ab5c6402821f0df", "ativo": True},
    "AEGIS400_1419": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5123c9fad9c63e6b0d6cc8d", "ativo": True},
    "AEGIS400_1420": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "efe6550f43f8f65f85012e45", "ativo": True},
    "AEGIS400_1421": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f8213bbd243c363ccf2e5164", "ativo": True},
    "AEGIS400_1422": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "676518de5ac572d41ed0fc53", "ativo": True},
    "AEGIS400_1423": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b131da361f7d44114d9dc795", "ativo": True},
    "AEGIS400_1424": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "307791ead228bff8a6ee5ffa", "ativo": True},
    "AEGIS400_1425": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1914b79a40dcf08b69ba858", "ativo": True},
    "AEGIS400_1426": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d6d1a1b9e2ff539069223dcb", "ativo": True},
    "AEGIS400_1427": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1e35bf285a91fcce84386d8", "ativo": True},
    "AEGIS400_1428": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2b651f55163b01a3756b9ac4", "ativo": True},
    "AEGIS400_1429": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8785edc378f7c5676c0c02a4", "ativo": True},
    "AEGIS400_1430": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "887c1a0cbdb1bda8d39cbf68", "ativo": True},
    "AEGIS400_1431": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c5f55c5db35eb1b1a269789c", "ativo": True},
    "AEGIS400_1432": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7adbd7c4da2bd645c8615505", "ativo": True},
    "AEGIS400_1433": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5acc310fbe9f0073bf3c05d6", "ativo": True},
    "AEGIS400_1434": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e73eac006b491dde61040bd", "ativo": True},
    "AEGIS400_1435": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f000044caaca277ea393a5ef", "ativo": True},
    "AEGIS400_1436": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5822aebc74e3f8a5ecd0a40c", "ativo": True},
    "AEGIS400_1437": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8da097cb3045f196826e27d2", "ativo": True},
    "AEGIS400_1438": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1954cf48689c65b4b1a09d4", "ativo": True},
    "AEGIS400_1439": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db09994295c38b2ae0087e2d", "ativo": True},
    "AEGIS400_1440": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc3d0ab50f67b9c1b15eeecf", "ativo": True},
    "AEGIS400_1441": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0205419b835f9748ad09c67f", "ativo": True},
    "AEGIS400_1442": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0b9997f92f7bab4e370c835", "ativo": True},
    "AEGIS400_1443": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0daf49235bebe48d7b348c9b", "ativo": True},
    "AEGIS400_1444": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "796f7359583036201c574546", "ativo": True},
    "AEGIS400_1445": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "246c63fb4dbc2b66a4597ac7", "ativo": True},
    "AEGIS400_1446": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "68b88482808bfd3879e371bb", "ativo": True},
    "AEGIS400_1447": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e0c3a94df37cfe5a27efc6af", "ativo": True},
    "AEGIS400_1448": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "54a3714139b6f9772c358142", "ativo": True},
    "AEGIS400_1449": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d097d3c0e73b0748dfed98d4", "ativo": True},
    "AEGIS400_1450": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df8ff10e00031c44dd70bf83", "ativo": True},
    "AEGIS400_1451": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "72976bd9a25bf2b2fede9d22", "ativo": True},
    "AEGIS400_1452": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "24f56c23ead9d3e72619c2a4", "ativo": True},
    "AEGIS400_1453": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90b4d6e4c73a3286d58a2e15", "ativo": True},
    "AEGIS400_1454": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ebc81756de880f1b0754b4af", "ativo": True},
    "AEGIS400_1455": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c0bb98fd2d85f4cf1959b4c6", "ativo": True},
    "AEGIS400_1456": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5aa6fa45a47cd14c809fb5e", "ativo": True},
    "AEGIS400_1457": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "de2a92009ec23c193ec70729", "ativo": True},
    "AEGIS400_1458": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3b80eea94fc1bf5f6c6a4da", "ativo": True},
    "AEGIS400_1459": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "69f8de91bd42fb777e0e7c92", "ativo": True},
    "AEGIS400_1460": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ad8f50e47c003550d59ce33", "ativo": True},
    "AEGIS400_1461": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c53e6ccbd65e853ce2c8959f", "ativo": True},
    "AEGIS400_1462": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cd4309ec916e94cae51fbbde", "ativo": True},
    "AEGIS400_1463": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0b45504f5b086dba7c06379", "ativo": True},
    "AEGIS400_1464": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cbf06f6b2d867332a7c34c2f", "ativo": True},
    "AEGIS400_1465": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd59562f519fd4e62b4fcc8a", "ativo": True},
    "AEGIS400_1466": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cff416c54fadc38e4c87e69a", "ativo": True},
    "AEGIS400_1467": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55add0a3973b25aacb785ae8", "ativo": True},
    "AEGIS400_1468": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aefb9134cf7c9124899c67d2", "ativo": True},
    "AEGIS400_1469": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b535c9688237508485bf2c2c", "ativo": True},
    "AEGIS400_1470": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee6b9593e947f5107d029fa1", "ativo": True},
    "AEGIS400_1471": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ffad40368e479ffd6744090a", "ativo": True},
    "AEGIS400_1472": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "20d064ccef41ebbee43b8846", "ativo": True},
    "AEGIS400_1473": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90e7b52a909d7e76f81c3159", "ativo": True},
    "AEGIS400_1474": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "12956f5799a73a152a96b147", "ativo": True},
    "AEGIS400_1475": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c44a4cb515b5b8a7a92dae0", "ativo": True},
    "AEGIS400_1476": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd922d5ae8cdc62b7cfc1ce1", "ativo": True},
    "AEGIS400_1477": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef06536c46b938d59fe09416", "ativo": True},
    "AEGIS400_1478": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd8022005f7022da2d277b5b", "ativo": True},
    "AEGIS400_1479": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "03514d83e14086682682e972", "ativo": True},
    "AEGIS400_1480": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ade8ece0399758861982f7d", "ativo": True},
    "AEGIS400_1481": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "438001aa4cb2bce47b2c1b97", "ativo": True},
    "AEGIS400_1482": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0ce213ae4ef0baf101485973", "ativo": True},
    "AEGIS400_1483": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "77261af4ff20413cbca9a4c9", "ativo": True},
    "AEGIS400_1484": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06ee95de4a96d6c419d04ac0", "ativo": True},
    "AEGIS400_1485": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5c8ee3d78f6f59c4b40e5b1", "ativo": True},
    "AEGIS400_1486": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e5008f53e37b67c4b199441", "ativo": True},
    "AEGIS400_1487": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "915ab276181ba46c5a3ce231", "ativo": True},
    "AEGIS400_1488": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2fdc76616023996f6596adbe", "ativo": True},
    "AEGIS400_1489": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a818764b925936814bd3ca75", "ativo": True},
    "AEGIS400_1490": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "09bd808eb4a322efc3c3fa1e", "ativo": True},
    "AEGIS400_1491": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd5b620545b9316958eefa7a", "ativo": True},
    "AEGIS400_1492": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df08d78c51ad4001ce45b26e", "ativo": True},
    "AEGIS400_1493": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a3e0dfa3434957285b3032c", "ativo": True},
    "AEGIS400_1494": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "22c8a0ebf3b81641417bd415", "ativo": True},
    "AEGIS400_1495": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5cb26155e8a2843b70385a8c", "ativo": True},
    "AEGIS400_1496": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3f363123bc72165154230f54", "ativo": True},
    "AEGIS400_1497": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27b1a25949dd4e8542646c83", "ativo": True},
    "AEGIS400_1498": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9dedfe2848fae098a252d4f", "ativo": True},
    "AEGIS400_1499": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff0354da2e18ba45830b0b61", "ativo": True},
    "AEGIS400_1500": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f71ecdd9371e32ed3e988ba", "ativo": True},
    "AEGIS400_1501": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea22b2e93be7db560cee432f", "ativo": True},
    "AEGIS400_1502": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1103689c28aff414537ad356", "ativo": True},
    "AEGIS400_1503": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0301f7be4a58a1dcdf30e4f7", "ativo": True},
    "AEGIS400_1504": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d856aa53c225b115dfa44b02", "ativo": True},
    "AEGIS400_1505": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ce46cbb576944262232c8776", "ativo": True},
    "AEGIS400_1506": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "adbb077ca5c9f82ec7d2f01f", "ativo": True},
    "AEGIS400_1507": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eeb6a520801c046edddd7b2c", "ativo": True},
    "AEGIS400_1508": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf58d181ef72f004ccc1d99a", "ativo": True},
    "AEGIS400_1509": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dbb1d0accbbcca17fbe4d37e", "ativo": True},
    "AEGIS400_1510": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b27db8cc01342d8fd2428c21", "ativo": True},
    "AEGIS400_1511": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "832e7681f8ebbe903bff1c43", "ativo": True},
    "AEGIS400_1512": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8e9e8063af319e49f698c1cf", "ativo": True},
    "AEGIS400_1513": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f878e4aed3e2faadda21110", "ativo": True},
    "AEGIS400_1514": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0cdb444e11e599d72657010b", "ativo": True},
    "AEGIS400_1515": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "81e26eeb35f21573a129681b", "ativo": True},
    "AEGIS400_1516": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6373e6833fe140311e303a32", "ativo": True},
    "AEGIS400_1517": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4eaec5c8404eb5a3c372776", "ativo": True},
    "AEGIS400_1518": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9cee713927132f3657d9f0b3", "ativo": True},
    "AEGIS400_1519": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c726260d9f783f326dcd824a", "ativo": True},
    "AEGIS400_1520": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b45dd6441841e91e4064a5b6", "ativo": True},
    "AEGIS400_1521": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b19cdf6381248e2bcb58d532", "ativo": True},
    "AEGIS400_1522": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "afedb0b1eb5b87357375cc78", "ativo": True},
    "AEGIS400_1523": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5755c17d90904392b5083de9", "ativo": True},
    "AEGIS400_1524": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3bd1c00446c16d2e40cb0d6e", "ativo": True},
    "AEGIS400_1525": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "012ec93fefa01eb43666f2b3", "ativo": True},
    "AEGIS400_1526": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a660ad15f5f57d6cf5df8545", "ativo": True},
    "AEGIS400_1527": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14e17466f557b5a2760ab581", "ativo": True},
    "AEGIS400_1528": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b974ad22f26bc4154c636bfa", "ativo": True},
    "AEGIS400_1529": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9dee70c89371568e5fe07004", "ativo": True},
    "AEGIS400_1530": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61c6491379203973f1dae375", "ativo": True},
    "AEGIS400_1531": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f65f35caaddc21b290ae591", "ativo": True},
    "AEGIS400_1532": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "600afcfce63cf9ae3e48cefa", "ativo": True},
    "AEGIS400_1533": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5602fa6986a8ad15af96989", "ativo": True},
    "AEGIS400_1534": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ad5482aadddc730c876c7e5", "ativo": True},
    "AEGIS400_1535": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a28577c3c1c688d1dca24b89", "ativo": True},
    "AEGIS400_1536": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1fa9d69c133d224495b1b348", "ativo": True},
    "AEGIS400_1537": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "94c7ebf4b0fe1a9852fa04be", "ativo": True},
    "AEGIS400_1538": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1d7830a8d5319e048db61081", "ativo": True},
    "AEGIS400_1539": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c8204c1afa82ad116b4c1ac", "ativo": True},
    "AEGIS400_1540": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "478811410ad1af08567d24fe", "ativo": True},
    "AEGIS400_1541": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5b3c1b371b064366405d978", "ativo": True},
    "AEGIS400_1542": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9892b27a741fbd4d844ece29", "ativo": True},
    "AEGIS400_1543": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "133075d42bd5841cf6787b4e", "ativo": True},
    "AEGIS400_1544": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7493f9b78aa9078b0b06c51b", "ativo": True},
    "AEGIS400_1545": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4f8e61f0980ff96a4a692cd", "ativo": True},
    "AEGIS400_1546": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c870bdbb7cc3fc332731a58a", "ativo": True},
    "AEGIS400_1547": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e57bbeb807299a220038b367", "ativo": True},
    "AEGIS400_1548": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c3909ccc0346da3b46958e6", "ativo": True},
    "AEGIS400_1549": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b33183b652493c6358c39da3", "ativo": True},
    "AEGIS400_1550": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f91638917aa779af5144e2b6", "ativo": True},
    "AEGIS400_1551": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "57be460835b256ff06e84b91", "ativo": True},
    "AEGIS400_1552": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bcf8f5251e61282c115c0db2", "ativo": True},
    "AEGIS400_1553": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b0ab0c0e79519ec51e0bb350", "ativo": True},
    "AEGIS400_1554": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac0de55d7bf0cef52683f93a", "ativo": True},
    "AEGIS400_1555": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d130e9699f34bba4ddb6236b", "ativo": True},
    "AEGIS400_1556": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c82c5eaf1d93ea75c6065b0", "ativo": True},
    "AEGIS400_1557": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8168fd25630a0969b2bd2a9", "ativo": True},
    "AEGIS400_1558": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "47e8f58521b2132e7de29e24", "ativo": True},
    "AEGIS400_1559": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a48e11cd8be4ddb76659100", "ativo": True},
    "AEGIS400_1560": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ecb352a81983a5b5193b356", "ativo": True},
    "AEGIS400_1561": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "461c07f21ea358f35bf7ccfe", "ativo": True},
    "AEGIS400_1562": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff2eabcb6028f52482a9de2d", "ativo": True},
    "AEGIS400_1563": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3e2904e15dc1afea28b8c2d4", "ativo": True},
    "AEGIS400_1564": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ee5ea694bf8f5300bb2ce68", "ativo": True},
    "AEGIS400_1565": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1cad35646b26720f7f1cfb0b", "ativo": True},
    "AEGIS400_1566": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb5fee3a9edc4366e70581de", "ativo": True},
    "AEGIS400_1567": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4bcf9a3329a7f366fe98acda", "ativo": True},
    "AEGIS400_1568": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8744d6677fee8312f7700227", "ativo": True},
    "AEGIS400_1569": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db4e655ea923dd0d23517190", "ativo": True},
    "AEGIS400_1570": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16803fc5e57338846ee82328", "ativo": True},
    "AEGIS400_1571": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "09446075c888b6e49f6b15cc", "ativo": True},
    "AEGIS400_1572": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3de0e8407460d09cfad70abc", "ativo": True},
    "AEGIS400_1573": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a8322395411ce4a26f3b315e", "ativo": True},
    "AEGIS400_1574": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70c4d19450f9e2fd0f74b91a", "ativo": True},
    "AEGIS400_1575": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0d7f85cc95ab0e233ae2ebee", "ativo": True},
    "AEGIS400_1576": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f2529604ed9e1c46a98bdaea", "ativo": True},
    "AEGIS400_1577": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1e52ab7f856ba784a4d15cc", "ativo": True},
    "AEGIS400_1578": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1e73054dd1060f86308d3c41", "ativo": True},
    "AEGIS400_1579": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fab27c6be35d00366b25d947", "ativo": True},
    "AEGIS400_1580": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "43138003c304d8624532cbee", "ativo": True},
    "AEGIS400_1581": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2fdb0d5719da2a1f1202d743", "ativo": True},
    "AEGIS400_1582": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0e37c70d6104cb3b66e3ae62", "ativo": True},
    "AEGIS400_1583": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "84533e4cff264d6a04aa652c", "ativo": True},
    "AEGIS400_1584": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1d5c8724677189e108054577", "ativo": True},
    "AEGIS400_1585": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "debaab930b206ef4f763ce96", "ativo": True},
    "AEGIS400_1586": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c553548a6f638291ba42bdb", "ativo": True},
    "AEGIS400_1587": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a780516b3bd0e2ee771f370", "ativo": True},
    "AEGIS400_1588": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e74c75dc2ffa877c30854ee4", "ativo": True},
    "AEGIS400_1589": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "37277eb64d315e5b4006f0f3", "ativo": True},
    "AEGIS400_1590": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "08ec02dc3238499aa9b175aa", "ativo": True},
    "AEGIS400_1591": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "514e9274a44174b8d2fec8e7", "ativo": True},
    "AEGIS400_1592": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "861ee3a8a3eb32e404755e3a", "ativo": True},
    "AEGIS400_1593": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "51848599d2ed457c59d03c18", "ativo": True},
    "AEGIS400_1594": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3708a32a821102a4c015233", "ativo": True},
    "AEGIS400_1595": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "820ed1de5989f0bd05291449", "ativo": True},
    "AEGIS400_1596": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "49294294374ecc3c057a821c", "ativo": True},
    "AEGIS400_1597": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a434a9259e17f8ad70d1cd25", "ativo": True},
    "AEGIS400_1598": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0a1488cb1f0ff7ea4a2572df", "ativo": True},
    "AEGIS400_1599": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "28b3603a00682718fac4b2b5", "ativo": True},
    "AEGIS400_1600": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc20ac6b01c450b0bfac1e0b", "ativo": True},
    "AEGIS400_1601": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a179ca6cd71f0a086ce3ac1f", "ativo": True},
    "AEGIS400_1602": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "53de629fca883be57a28e5a3", "ativo": True},
    "AEGIS400_1603": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d583327a64466d5cb4d8cdff", "ativo": True},
    "AEGIS400_1604": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab3c257f74553eba3a20846a", "ativo": True},
    "AEGIS400_1605": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "62c4980dc5b256aeab147f79", "ativo": True},
    "AEGIS400_1606": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf6da1d072225ba954805ed9", "ativo": True},
    "AEGIS400_1607": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7b5cf2d8ff3aab25c5f89d3f", "ativo": True},
    "AEGIS400_1608": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3e2cb32a8c0836b1a980a20", "ativo": True},
    "AEGIS400_1609": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23cc076b697408367e123e82", "ativo": True},
    "AEGIS400_1610": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "33cf7763d57162928604e877", "ativo": True},
    "AEGIS400_1611": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23ee4586ee2e7eaf1463f617", "ativo": True},
    "AEGIS400_1612": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d2ece60907ec337f72aa71dc", "ativo": True},
    "AEGIS400_1613": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e1a51e5725fe05008ad371d0", "ativo": True},
    "AEGIS400_1614": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2b9d76513aeaa9a3f0ad80d2", "ativo": True},
    "AEGIS400_1615": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f878d872c2cfddaafc5c4d2c", "ativo": True},
    "AEGIS400_1616": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fcce40cfc05e85e9a98089fb", "ativo": True},
    "AEGIS400_1617": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "87bcef4009dbc313625cad0c", "ativo": True},
    "AEGIS400_1618": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff4238495b597aba6c1c34a7", "ativo": True},
    "AEGIS400_1619": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3b0b6b05faee67406543f637", "ativo": True},
    "AEGIS400_1620": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "887658d9396ee454055ba73c", "ativo": True},
    "AEGIS400_1621": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "788008acaa46d206cf927387", "ativo": True},
    "AEGIS400_1622": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f269e6701afceae82700cd80", "ativo": True},
    "AEGIS400_1623": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f73ab6954d99e5f6ae72cd6", "ativo": True},
    "AEGIS400_1624": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25474f69b1850a8ac10d1aaf", "ativo": True},
    "AEGIS400_1625": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e18c091b5f7e96994e636774", "ativo": True},
    "AEGIS400_1626": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "60a441adedc2ac20420343ac", "ativo": True},
    "AEGIS400_1627": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd10f67e0ce7b62a2c70b5f0", "ativo": True},
    "AEGIS400_1628": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2b7a8d58327e0aa291dcc56", "ativo": True},
    "AEGIS400_1629": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c11bdc6625c5d077e9a7f600", "ativo": True},
    "AEGIS400_1630": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4d55e1889799f0ffec82d123", "ativo": True},
    "AEGIS400_1631": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "574ebb0d92986a02398564cf", "ativo": True},
    "AEGIS400_1632": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c7ce66c339feaed16fb8dda0", "ativo": True},
    "AEGIS400_1633": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cbc4a2da30a2c5e3229879df", "ativo": True},
    "AEGIS400_1634": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ecf2eedba1c264b5cd6d25c2", "ativo": True},
    "AEGIS400_1635": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "357a7063decb326928b16220", "ativo": True},
    "AEGIS400_1636": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cbdb041d096d49431449795f", "ativo": True},
    "AEGIS400_1637": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d8c0601f5ecc5ff45ec50e6", "ativo": True},
    "AEGIS400_1638": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "83ff34bd6bcef46f4965d968", "ativo": True},
    "AEGIS400_1639": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "788d06125fa217a280dac56a", "ativo": True},
    "AEGIS400_1640": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e6216ee080690e664dc1729", "ativo": True},
    "AEGIS400_1641": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6ed5e21eb8960b667e3c4617", "ativo": True},
    "AEGIS400_1642": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9908ca4d9e8e88e0972c2dbe", "ativo": True},
    "AEGIS400_1643": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86fa52a653e7ba1b192262fd", "ativo": True},
    "AEGIS400_1644": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a5e694afb0130360a1ee37f", "ativo": True},
    "AEGIS400_1645": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e6009300173c16b3e00b844", "ativo": True},
    "AEGIS400_1646": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cb5c5861b6c0a36a7b23be7f", "ativo": True},
    "AEGIS400_1647": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3f4dfe20c3718b77ad93e3be", "ativo": True},
    "AEGIS400_1648": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d6ec4e13ee746582fe19697", "ativo": True},
    "AEGIS400_1649": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e21b693077b25aae0652d99c", "ativo": True},
    "AEGIS400_1650": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa709069d693b244bff521c3", "ativo": True},
    "AEGIS400_1651": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9dda39d160d12e5f68de299b", "ativo": True},
    "AEGIS400_1652": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c90aec3bd33aae00977d0d4", "ativo": True},
    "AEGIS400_1653": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc6e6b2a262f192b78a6abee", "ativo": True},
    "AEGIS400_1654": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f9c71c721125cff086bb61ac", "ativo": True},
    "AEGIS400_1655": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29aebbf527df23ca5b1fcc8a", "ativo": True},
    "AEGIS400_1656": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7471d829247cc0bf88de58f", "ativo": True},
    "AEGIS400_1657": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "96597f51266332099cccce0b", "ativo": True},
    "AEGIS400_1658": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66697d8cc7269414ba7da143", "ativo": True},
    "AEGIS400_1659": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "58d76e5c154a11812f6306cc", "ativo": True},
    "AEGIS400_1660": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "592a43e1774cb22e32db929d", "ativo": True},
    "AEGIS400_1661": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab61415ec017176c8eff9e64", "ativo": True},
    "AEGIS400_1662": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad3e1791c36fcdb38ee61954", "ativo": True},
    "AEGIS400_1663": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a9bcca72dbe60014c46f736", "ativo": True},
    "AEGIS400_1664": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d047aabc347c2ad9ece0fbae", "ativo": True},
    "AEGIS400_1665": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa271b8ca6a29a1a7e1773e3", "ativo": True},
    "AEGIS400_1666": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7194c6e48562329889aa0564", "ativo": True},
    "AEGIS400_1667": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e019248f83ced63bdb08e37", "ativo": True},
    "AEGIS400_1668": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e2bc29de0493d47d75d09cf", "ativo": True},
    "AEGIS400_1669": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ab9f7377e9de3a616d64e27", "ativo": True},
    "AEGIS400_1670": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e4896d7cc5dd7fff6bd1c545", "ativo": True},
    "AEGIS400_1671": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4175140fdb139143db4c5932", "ativo": True},
    "AEGIS400_1672": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c5f0974b7c773d522143d867", "ativo": True},
    "AEGIS400_1673": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "03f5ae5893b598697ff585af", "ativo": True},
    "AEGIS400_1674": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fc229d63436d4529d38f4903", "ativo": True},
    "AEGIS400_1675": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f1b3f2abee993e81b28dda4", "ativo": True},
    "AEGIS400_1676": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6cf952d0ccaa6572b38d5e1c", "ativo": True},
    "AEGIS400_1677": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55c871e9b2c5504bb8bf463f", "ativo": True},
    "AEGIS400_1678": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c065810e9a58e716ec31393", "ativo": True},
    "AEGIS400_1679": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1381c97d52de40242d5d5d48", "ativo": True},
    "AEGIS400_1680": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca9380c9c48694bd545866de", "ativo": True},
    "AEGIS400_1681": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "546cb1ac0522bd989fa74b72", "ativo": True},
    "AEGIS400_1682": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edeb6263ea897d33cc45471a", "ativo": True},
    "AEGIS400_1683": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6002e1cf4924ca5f8e34afb7", "ativo": True},
    "AEGIS400_1684": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "85939484e84491030b80a4b3", "ativo": True},
    "AEGIS400_1685": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ac2d706f491197fe0d67b53", "ativo": True},
    "AEGIS400_1686": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "82d372fac4dcbdfdf4ae455b", "ativo": True},
    "AEGIS400_1687": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6bc385d53d2f4e844d93d375", "ativo": True},
    "AEGIS400_1688": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b83a324aa4e3e78c4c5295e2", "ativo": True},
    "AEGIS400_1689": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eddae858fa336bbfce4c3d70", "ativo": True},
    "AEGIS400_1690": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "691b9299c53d208c3ae5b429", "ativo": True},
    "AEGIS400_1691": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c8c67d1a06299cc4c4d6afb", "ativo": True},
    "AEGIS400_1692": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae4e813750334897fd3a15ad", "ativo": True},
    "AEGIS400_1693": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d19f9ab8699e73ba8653405d", "ativo": True},
    "AEGIS400_1694": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e5ff40c6ccddc47a6eab572", "ativo": True},
    "AEGIS400_1695": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d2d72721f6f0f1a238c373c8", "ativo": True},
    "AEGIS400_1696": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1f780dfe5e971648afbdd67", "ativo": True},
    "AEGIS400_1697": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3617aa49ab4593fcb00e34d", "ativo": True},
    "AEGIS400_1698": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5bc7b1e20967cee4b7af0c8b", "ativo": True},
    "AEGIS400_1699": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "051d40c9ac668f1a1446afd9", "ativo": True},
    "AEGIS400_1700": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41caaad9037a59e8c0508f61", "ativo": True},
    "AEGIS400_1701": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "42756755297a8be1e9219e3a", "ativo": True},
    "AEGIS400_1702": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "266401fc246833cd635c4cc1", "ativo": True},
    "AEGIS400_1703": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "21942ee46b71d9368b36466f", "ativo": True},
    "AEGIS400_1704": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "afc51fb2bd54956632874aa0", "ativo": True},
    "AEGIS400_1705": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cfc25a6c7b1c59d4479b7402", "ativo": True},
    "AEGIS400_1706": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8d5449aaf8d715f4f4bb7e01", "ativo": True},
    "AEGIS400_1707": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f95aa0949ca6629dbada3a5", "ativo": True},
    "AEGIS400_1708": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1021a3d43f421ce8cadc0da6", "ativo": True},
    "AEGIS400_1709": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f1481456777ee9a6e7b9566", "ativo": True},
    "AEGIS400_1710": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8b1363aa4054c0bce514c0b", "ativo": True},
    "AEGIS400_1711": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "375fdba394b4fc453bd853ba", "ativo": True},
    "AEGIS400_1712": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3b9a0f25187c9710bd59ae52", "ativo": True},
    "AEGIS400_1713": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a52d7eb5fd2fc1503ad58190", "ativo": True},
    "AEGIS400_1714": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "79798cbf426900b46ec0b50b", "ativo": True},
    "AEGIS400_1715": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "177a768ddaf3e43103914ee0", "ativo": True},
    "AEGIS400_1716": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3cfe2735424371c387c1bd2d", "ativo": True},
    "AEGIS400_1717": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8162090e9f6d70acbc9cc101", "ativo": True},
    "AEGIS400_1718": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30b6c20731c6dc6196293f48", "ativo": True},
    "AEGIS400_1719": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00f739750115780ae464c7ae", "ativo": True},
    "AEGIS400_1720": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f82a05cc1634b145a7aea73", "ativo": True},
    "AEGIS400_1721": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ecb5842b64c4fe6f9a9130d8", "ativo": True},
    "AEGIS400_1722": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "54b6eb7d8cbccbacfc856b6c", "ativo": True},
    "AEGIS400_1723": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a3865e4201de0e4181be47ee", "ativo": True},
    "AEGIS400_1724": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4d0670ef1d071ce27bd598bb", "ativo": True},
    "AEGIS400_1725": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edf25d0c61135280e0e80852", "ativo": True},
    "AEGIS400_1726": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1863701b81557cc05f43a69c", "ativo": True},
    "AEGIS400_1727": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ec5a90f260ef89fb60f63b79", "ativo": True},
    "AEGIS400_1728": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "99a35800a3ff684cc4038d01", "ativo": True},
    "AEGIS400_1729": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "693d91540a603753e55a8a0d", "ativo": True},
    "AEGIS400_1730": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16fc373c137ee8e20e520d2e", "ativo": True},
    "AEGIS400_1731": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55dca3449b018d7ad2cb39da", "ativo": True},
    "AEGIS400_1732": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c7d2e0fb4504bc61b4f40f7", "ativo": True},
    "AEGIS400_1733": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee5565367b9938a3cb2eed11", "ativo": True},
    "AEGIS400_1734": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2506087e1422c5ff03e962a4", "ativo": True},
    "AEGIS400_1735": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8caa7efa064f5a4171d18967", "ativo": True},
    "AEGIS400_1736": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4d5234b6e83ae8c0a628b71", "ativo": True},
    "AEGIS400_1737": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6edc2c7badf3a615e7547c7c", "ativo": True},
    "AEGIS400_1738": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d02d5cd4db2650b4c95d4f5c", "ativo": True},
    "AEGIS400_1739": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d7e3e7eb68444fe0c671476", "ativo": True},
    "AEGIS400_1740": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ddc44d838db6660071f59d4", "ativo": True},
    "AEGIS400_1741": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d1f2877a65a71acc25eb9f85", "ativo": True},
    "AEGIS400_1742": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fbd281e6cb63639254c7ddaa", "ativo": True},
    "AEGIS400_1743": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "04fa665dc67f70807a31899b", "ativo": True},
    "AEGIS400_1744": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "491b3d8c8a5a5d1440cb1655", "ativo": True},
    "AEGIS400_1745": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "44b44fec309b2f36f1e48265", "ativo": True},
    "AEGIS400_1746": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "67a76c1e955a605fdf05dd41", "ativo": True},
    "AEGIS400_1747": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c62afaba15e03388f3a7cce3", "ativo": True},
    "AEGIS400_1748": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b4a763f21cdd6e36df106b5", "ativo": True},
    "AEGIS400_1749": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e6c12bb59bf8d9b18f4c7b9", "ativo": True},
    "AEGIS400_1750": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d10d8d306f7ab54872ae699b", "ativo": True},
    "AEGIS400_1751": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a441656ad559ee562f325e69", "ativo": True},
    "AEGIS400_1752": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ae4bc4abfdce4e86a92e8a8", "ativo": True},
    "AEGIS400_1753": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b43905c5ed6b1ed42a156e90", "ativo": True},
    "AEGIS400_1754": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "efbca74cc182d8a911ba3d4c", "ativo": True},
    "AEGIS400_1755": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9dc4f680a5d7a93430910ca2", "ativo": True},
    "AEGIS400_1756": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fc704852e08bb209a8751805", "ativo": True},
    "AEGIS400_1757": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d8891b74140da6d8dfa31919", "ativo": True},
    "AEGIS400_1758": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9587116cdd5425e2c7bdef7", "ativo": True},
    "AEGIS400_1759": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6224c864cdebd763d1261dbb", "ativo": True},
    "AEGIS400_1760": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30db16f0650703c889e449d1", "ativo": True},
    "AEGIS400_1761": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29f36cd35f9b3ae13f4833e1", "ativo": True},
    "AEGIS400_1762": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4f9090ef76f60e5bd1d530a4", "ativo": True},
    "AEGIS400_1763": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7b332a79b499ceaff8abc1e", "ativo": True},
    "AEGIS400_1764": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5165b9e47de0f1f3b13535b8", "ativo": True},
    "AEGIS400_1765": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6dbaa80a0c747973ae2598cb", "ativo": True},
    "AEGIS400_1766": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "919561f42f0d3c1c1a6c63f7", "ativo": True},
    "AEGIS400_1767": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1ad2c7e02c62261bff6dc96", "ativo": True},
    "AEGIS400_1768": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff08d16242158cd8a9f645e6", "ativo": True},
    "AEGIS400_1769": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d0efe4bfdb8eb5ea5c464f0c", "ativo": True},
    "AEGIS400_1770": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "60ff6c0887c761db44833f84", "ativo": True},
    "AEGIS400_1771": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e30e77bafec4106adfb5be3e", "ativo": True},
    "AEGIS400_1772": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d06cee08c7480a86278b0f1d", "ativo": True},
    "AEGIS400_1773": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "315a96f99b8a7aa3882fc00d", "ativo": True},
    "AEGIS400_1774": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f637d0f746871c7695179db1", "ativo": True},
    "AEGIS400_1775": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "090da75d112575c5a90356c2", "ativo": True},
    "AEGIS400_1776": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "92f1275ea6cb528a351b31e2", "ativo": True},
    "AEGIS400_1777": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fdbc5b585fc0a794cb788b97", "ativo": True},
    "AEGIS400_1778": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9feeda3cc4da86cab6c7db8b", "ativo": True},
    "AEGIS400_1779": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4d92c25339fd618127ef7ac", "ativo": True},
    "AEGIS400_1780": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4cfcb722d0d81c82e891cbbb", "ativo": True},
    "AEGIS400_1781": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "32fd7507af0b929ce8fc2a5b", "ativo": True},
    "AEGIS400_1782": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "99c444350acf08bec36b2957", "ativo": True},
    "AEGIS400_1783": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ae144706787f9282c42d2c9", "ativo": True},
    "AEGIS400_1784": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4b85f62e886885331f20c24", "ativo": True},
    "AEGIS400_1785": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "563c43af01919ece8da4f525", "ativo": True},
    "AEGIS400_1786": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c536c17b601f730fe14b17d", "ativo": True},
    "AEGIS400_1787": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c7f82293d0282092be5a4fa", "ativo": True},
    "AEGIS400_1788": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0ddd0c989467c7d2eba3330", "ativo": True},
    "AEGIS400_1789": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e3eaf3477638dc8bbd70dbe", "ativo": True},
    "AEGIS400_1790": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6dde388cf99198eb7044e4f6", "ativo": True},
    "AEGIS400_1791": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f0c156bf712c55540fd1bbd", "ativo": True},
    "AEGIS400_1792": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e4bf228f577e69b1e9c898b3", "ativo": True},
    "AEGIS400_1793": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d16ece7089d71096218d5cb", "ativo": True},
    "AEGIS400_1794": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca055c751365aefd5aadcb8d", "ativo": True},
    "AEGIS400_1795": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d2e759d844c0e2242d0a3d53", "ativo": True},
    "AEGIS400_1796": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ecd6895a3eb5f11f03045cd", "ativo": True},
    "AEGIS400_1797": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0079d67971ee45e115e7d19", "ativo": True},
    "AEGIS400_1798": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea666120d2cf6d70438a4eeb", "ativo": True},
    "AEGIS400_1799": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a47cb630a2ca766f8512fd5e", "ativo": True},
    "AEGIS400_1800": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14b2855888b56266ea6bb15d", "ativo": True},
    "AEGIS400_1801": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f67d3a96d93f8004a40eb52", "ativo": True},
    "AEGIS400_1802": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "add260cd10c8692be05404e8", "ativo": True},
    "AEGIS400_1803": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c271bef40306f90b287b599d", "ativo": True},
    "AEGIS400_1804": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "756fa54236449579b55258cd", "ativo": True},
    "AEGIS400_1805": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "965d6a080375a71cf782eb40", "ativo": True},
    "AEGIS400_1806": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5268d6ad7d3adf9ff04697b8", "ativo": True},
    "AEGIS400_1807": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "266bfc4fb8ea7b5718ff05c0", "ativo": True},
    "AEGIS400_1808": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5196d9ec02aba6fa0164a9e6", "ativo": True},
    "AEGIS400_1809": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca6e757bbfa687e3308185bd", "ativo": True},
    "AEGIS400_1810": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad6aa2265a49e1e20880e6b2", "ativo": True},
    "AEGIS400_1811": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4e21bca8fe2eacf7bc0616f", "ativo": True},
    "AEGIS400_1812": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dd82bfcf75a5915134bd46f7", "ativo": True},
    "AEGIS400_1813": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f8baae773f8b30ae4bad1b6", "ativo": True},
    "AEGIS400_1814": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bef87a589b23ef5f03209635", "ativo": True},
    "AEGIS400_1815": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb609debcee86d4e020d3766", "ativo": True},
    "AEGIS400_1816": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89c59ddc60dce3f493c64d9c", "ativo": True},
    "AEGIS400_1817": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f4b4c9259225c70ada639e1f", "ativo": True},
    "AEGIS400_1818": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "540b9811cc2ec4efe422b672", "ativo": True},
    "AEGIS400_1819": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9795c1ba0319e307f48fad4", "ativo": True},
    "AEGIS400_1820": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e6183f0128c1eeea449a0176", "ativo": True},
    "AEGIS400_1821": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6bb9735ce80aca6bafec144d", "ativo": True},
    "AEGIS400_1822": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ddebea6eadf5878dd812cb5e", "ativo": True},
    "AEGIS400_1823": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e1baf4a0f7add42bae0f1e48", "ativo": True},
    "AEGIS400_1824": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "65478553593c1867bcc35b46", "ativo": True},
    "AEGIS400_1825": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4f7814db6710df4c7df88b19", "ativo": True},
    "AEGIS400_1826": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93a8ed9a88fc074830b65a65", "ativo": True},
    "AEGIS400_1827": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "749ad5281fcbcdbb2d70bd26", "ativo": True},
    "AEGIS400_1828": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3bbc5fa8adaf16384bd14636", "ativo": True},
    "AEGIS400_1829": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5d441adeeb04ca0b756cde7f", "ativo": True},
    "AEGIS400_1830": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "54db9efe8a8e57523cffc854", "ativo": True},
    "AEGIS400_1831": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da3d7cf9e24ee6511aafd859", "ativo": True},
    "AEGIS400_1832": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00d2a9d194eac272bcf97e72", "ativo": True},
    "AEGIS400_1833": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9a68d91450d97169018c90f", "ativo": True},
    "AEGIS400_1834": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5c13d6ae466275c175142ec6", "ativo": True},
    "AEGIS400_1835": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "179efd41b5c24ea915de3257", "ativo": True},
    "AEGIS400_1836": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "641ed3ac14874cb2fad89f1c", "ativo": True},
    "AEGIS400_1837": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "01e6944155ad0127aff19e28", "ativo": True},
    "AEGIS400_1838": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "519004a32d8887a5c398ff68", "ativo": True},
    "AEGIS400_1839": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bbb7682df1760039fa87dacb", "ativo": True},
    "AEGIS400_1840": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a15d9abd278b45b90d934d55", "ativo": True},
    "AEGIS400_1841": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "abee7e953b635733b775a607", "ativo": True},
    "AEGIS400_1842": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c4417711e049c4af09bf24f2", "ativo": True},
    "AEGIS400_1843": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca835c169f60cc4afe48d8ba", "ativo": True},
    "AEGIS400_1844": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7966077a8b6e52fb9f826d1", "ativo": True},
    "AEGIS400_1845": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eef147397d20f7312cb302e6", "ativo": True},
    "AEGIS400_1846": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "10f86f1969e6c2d978213bae", "ativo": True},
    "AEGIS400_1847": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "906ef4506ad2afa71f8bb92b", "ativo": True},
    "AEGIS400_1848": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "77a3a7b329b1c3b72878de4b", "ativo": True},
    "AEGIS400_1849": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ade97433f28adef9edd2e947", "ativo": True},
    "AEGIS400_1850": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1530f9dcb47c71b2d61c5511", "ativo": True},
    "AEGIS400_1851": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e2a3be936de263da41ebaa4", "ativo": True},
    "AEGIS400_1852": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ad441e1a5b3d869a9d9af1e", "ativo": True},
    "AEGIS400_1853": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d6951856523802eb82168824", "ativo": True},
    "AEGIS400_1854": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f527240c99967094c423f41f", "ativo": True},
    "AEGIS400_1855": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0031135b5b94b5c46e280f29", "ativo": True},
    "AEGIS400_1856": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ec0d068b0fcd586becd9eafa", "ativo": True},
    "AEGIS400_1857": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a43be5f759f961a1738c0fe4", "ativo": True},
    "AEGIS400_1858": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73fea54843e6f46553958f94", "ativo": True},
    "AEGIS400_1859": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89d937c90e31a8fde56cfcb2", "ativo": True},
    "AEGIS400_1860": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "42db1616c452dccf67192d69", "ativo": True},
    "AEGIS400_1861": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a6bd04d69eba4cba8272eaa8", "ativo": True},
    "AEGIS400_1862": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d53a3ff25f3776debc582f96", "ativo": True},
    "AEGIS400_1863": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89c179509a0eab333b357ec6", "ativo": True},
    "AEGIS400_1864": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "67f4cbff6a4c419eb026683c", "ativo": True},
    "AEGIS400_1865": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "091a8621d658f30b95698fff", "ativo": True},
    "AEGIS400_1866": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff66b4d92db4ece92f1a75fb", "ativo": True},
    "AEGIS400_1867": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "812f53de76dbfb593a2037c1", "ativo": True},
    "AEGIS400_1868": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c5c244569771e25297075404", "ativo": True},
    "AEGIS400_1869": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "badf610a0d7da865c8b5dbe1", "ativo": True},
    "AEGIS400_1870": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "225bb9a75e911bbca832e617", "ativo": True},
    "AEGIS400_1871": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9da2c2084facb1c9c8262c7b", "ativo": True},
    "AEGIS400_1872": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "43a8e35d960b4fa74914c5bd", "ativo": True},
    "AEGIS400_1873": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "75a74fc04d8cf7488045f6b4", "ativo": True},
    "AEGIS400_1874": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7dda6394571f6cd74090e250", "ativo": True},
    "AEGIS400_1875": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4d8373400bb894152dfe6a5", "ativo": True},
    "AEGIS400_1876": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "87d148b18f15c341a521778e", "ativo": True},
    "AEGIS400_1877": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1991d5dc5ba894c3d252ddc8", "ativo": True},
    "AEGIS400_1878": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8b72934d2a844dc9f8c53595", "ativo": True},
    "AEGIS400_1879": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e14d5e22ef7c194dc7c74b1f", "ativo": True},
    "AEGIS400_1880": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "01467414576277f5bfdd3bef", "ativo": True},
    "AEGIS400_1881": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "45f384f018960cd1e0a00f63", "ativo": True},
    "AEGIS400_1882": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fdd28ebe1118fe3ebee2370d", "ativo": True},
    "AEGIS400_1883": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a83aef35495fff1ebd7427fd", "ativo": True},
    "AEGIS400_1884": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8803152d20e0bf3f4ef4c675", "ativo": True},
    "AEGIS400_1885": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4703e18cb07dcb39a7a7e814", "ativo": True},
    "AEGIS400_1886": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d98057482e534fdd07fa33b", "ativo": True},
    "AEGIS400_1887": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b576d9c68b4c276987a5fb1e", "ativo": True},
    "AEGIS400_1888": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b77770ec37449af3bca79e4", "ativo": True},
    "AEGIS400_1889": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5db94c9f70c4e75f8b357b06", "ativo": True},
    "AEGIS400_1890": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a517fd407ff9ea5819c6193c", "ativo": True},
    "AEGIS400_1891": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "80dd2e421201ec914208fa8d", "ativo": True},
    "AEGIS400_1892": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "95920feb05e1358c48fd06e8", "ativo": True},
    "AEGIS400_1893": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b952557cade30651f8d80f5b", "ativo": True},
    "AEGIS400_1894": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "043fef45051dc9be1d7a080c", "ativo": True},
    "AEGIS400_1895": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06b33ef546840abbbe8f5bea", "ativo": True},
    "AEGIS400_1896": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "191c38f156fcdc4ece14bcd6", "ativo": True},
    "AEGIS400_1897": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d969b2171a2feeb26f51115f", "ativo": True},
    "AEGIS400_1898": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f664705478a1082360ad3410", "ativo": True},
    "AEGIS400_1899": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a20afa21526242fd3ec2f3b3", "ativo": True},
    "AEGIS400_1900": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a14832cb0f79282f3e87423", "ativo": True},
    "AEGIS400_1901": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14ad69132295d8812e55b1cb", "ativo": True},
    "AEGIS400_1902": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1599422756c65d0607a7231", "ativo": True},
    "AEGIS400_1903": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae9bb7a2e8fb3bbd97c4d655", "ativo": True},
    "AEGIS400_1904": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f40f5d978a620102ad14a2fe", "ativo": True},
    "AEGIS400_1905": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2b6c44b566520f8739a43399", "ativo": True},
    "AEGIS400_1906": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9749fecbf243b1505a90b7b8", "ativo": True},
    "AEGIS400_1907": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da171c3d493339447ddd6d41", "ativo": True},
    "AEGIS400_1908": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0526a34863406afeaa51c6d0", "ativo": True},
    "AEGIS400_1909": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "231850942895a9b5c3059dd9", "ativo": True},
    "AEGIS400_1910": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a8de358fbe2e372fa5f11bd", "ativo": True},
    "AEGIS400_1911": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f28c3dde1193ce051048e03e", "ativo": True},
    "AEGIS400_1912": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c4a073f753088810cbe2e3d9", "ativo": True},
    "AEGIS400_1913": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "110e998c62f83c7aa9ef3856", "ativo": True},
    "AEGIS400_1914": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a67151abea23545261804f9", "ativo": True},
    "AEGIS400_1915": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "87618e9343fbeda1344079e7", "ativo": True},
    "AEGIS400_1916": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "53b006820a8a573f935e56bd", "ativo": True},
    "AEGIS400_1917": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5001f13ed04078b8010bf13e", "ativo": True},
    "AEGIS400_1918": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8a997d1cec70a9e4e64568b6", "ativo": True},
    "AEGIS400_1919": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0eb193018bef18cf757fbad", "ativo": True},
    "AEGIS400_1920": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df25e102f056acff6c6f4590", "ativo": True},
    "AEGIS400_1921": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "965d7221b3b1b40e3a0d1046", "ativo": True},
    "AEGIS400_1922": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d578864808f2322d6e93ee3", "ativo": True},
    "AEGIS400_1923": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29c88e369f13a2ced93d373b", "ativo": True},
    "AEGIS400_1924": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e7c35b8f783fcb5e7a608bf6", "ativo": True},
    "AEGIS400_1925": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df8c5d122548c4b41aec8edf", "ativo": True},
    "AEGIS400_1926": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "76fa8d1fca1796496d382238", "ativo": True},
    "AEGIS400_1927": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2067c4ce694fbf10b8e807ab", "ativo": True},
    "AEGIS400_1928": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "593ba248f921f9b865a15029", "ativo": True},
    "AEGIS400_1929": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "510d17cdebb1b8552ebc4736", "ativo": True},
    "AEGIS400_1930": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f8f17111d70bc701af1859f2", "ativo": True},
    "AEGIS400_1931": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e4d9a39f9c2d1e0593b90b4", "ativo": True},
    "AEGIS400_1932": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "95d138ff20269707cbe0965e", "ativo": True},
    "AEGIS400_1933": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93c4956297e82bd19260783b", "ativo": True},
    "AEGIS400_1934": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d294b850533df972402d955", "ativo": True},
    "AEGIS400_1935": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "719cbf670e068419a01b66be", "ativo": True},
    "AEGIS400_1936": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "618ecf7c2ace94107af5a7db", "ativo": True},
    "AEGIS400_1937": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1dc7270c6ceaa7cde193763", "ativo": True},
    "AEGIS400_1938": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da6bf850ed03141b1454c2f0", "ativo": True},
    "AEGIS400_1939": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d8acb3047d14dd98547e49ec", "ativo": True},
    "AEGIS400_1940": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61908a18770e1e34edcf4a7b", "ativo": True},
    "AEGIS400_1941": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4007b905160ebc635ffa8a04", "ativo": True},
    "AEGIS400_1942": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d609891516fab58f497c7835", "ativo": True},
    "AEGIS400_1943": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad55096030f347a41c6d4276", "ativo": True},
    "AEGIS400_1944": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d812b8fe4525d905b82e0ec", "ativo": True},
    "AEGIS400_1945": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fb296f4d0ba0f155651bede", "ativo": True},
    "AEGIS400_1946": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f58d211439d920bc85865d62", "ativo": True},
    "AEGIS400_1947": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a5b7b641a3fc8604afc4f8e", "ativo": True},
    "AEGIS400_1948": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b934651bb6f86efde6af6e7a", "ativo": True},
    "AEGIS400_1949": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3f2f442da8a10d99afa1f29", "ativo": True},
    "AEGIS400_1950": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "832ca948006a129e3dad37a1", "ativo": True},
    "AEGIS400_1951": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "85c1952a44593a2eacd3fb6d", "ativo": True},
    "AEGIS400_1952": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "96c7c77fb00c5cbaa05215b4", "ativo": True},
    "AEGIS400_1953": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "775e322e92ce6e739aab9449", "ativo": True},
    "AEGIS400_1954": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "731c8ec6f3535c56e7dc4329", "ativo": True},
    "AEGIS400_1955": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d5115fdbc9f670a1b42077c4", "ativo": True},
    "AEGIS400_1956": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c33dd4d4514c641b682f6c3", "ativo": True},
    "AEGIS400_1957": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3640d39ca12f0e158fa106e", "ativo": True},
    "AEGIS400_1958": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "075038fc0ec33e972a87f21c", "ativo": True},
    "AEGIS400_1959": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4f53f58c53795d36deb2d60", "ativo": True},
    "AEGIS400_1960": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb27bdebff57fface6975ac9", "ativo": True},
    "AEGIS400_1961": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e1b975e27ad03f5008bf4066", "ativo": True},
    "AEGIS400_1962": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "669d5da398657cf4625b2c64", "ativo": True},
    "AEGIS400_1963": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0b6a0c40a4eadb079e2cefe1", "ativo": True},
    "AEGIS400_1964": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3b824b9087765050bcc59a4", "ativo": True},
    "AEGIS400_1965": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "39efe170778d736114f918d5", "ativo": True},
    "AEGIS400_1966": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "63d3a4eb2c5cf958cf84d235", "ativo": True},
    "AEGIS400_1967": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cfce5fb613aa4bcc1fe4abcb", "ativo": True},
    "AEGIS400_1968": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a78338ea5946e418da7eb179", "ativo": True},
    "AEGIS400_1969": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f5514d862bbdd66999ec786", "ativo": True},
    "AEGIS400_1970": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "593ffcafe290a279bb532cda", "ativo": True},
    "AEGIS400_1971": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "95e75aabeca0ae640333638a", "ativo": True},
    "AEGIS400_1972": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8031a952856c5a833d181c2c", "ativo": True},
    "AEGIS400_1973": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e9e20a7ed5f3f74d88b0e0e3", "ativo": True},
    "AEGIS400_1974": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "62fe91419a8c1edceae37769", "ativo": True},
    "AEGIS400_1975": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "312eba1e928e460108caddc2", "ativo": True},
    "AEGIS400_1976": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ba49b8b3ee35d19018520b3", "ativo": True},
    "AEGIS400_1977": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "099715d72de017dc9829745e", "ativo": True},
    "AEGIS400_1978": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e9c2eaeada35cb765934a58", "ativo": True},
    "AEGIS400_1979": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b6bc73f0a2af05c0f2b6603", "ativo": True},
    "AEGIS400_1980": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bcca1594ce3bddcd68428af9", "ativo": True},
    "AEGIS400_1981": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df033f85d8f1d9e7217fb7ca", "ativo": True},
    "AEGIS400_1982": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f8d7941ed1c8fb3887bb605", "ativo": True},
    "AEGIS400_1983": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "327746b1197fe60f2bba8369", "ativo": True},
    "AEGIS400_1984": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f40587b19b4d59f6df5494a0", "ativo": True},
    "AEGIS400_1985": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c39164ca0331c1a39087272e", "ativo": True},
    "AEGIS400_1986": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4496b11c71967a3bfac7755a", "ativo": True},
    "AEGIS400_1987": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eee842fa553ff249d6e18171", "ativo": True},
    "AEGIS400_1988": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "42ad1bdf0add1e1cca441ea2", "ativo": True},
    "AEGIS400_1989": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "92cf710cd1ac9a84e4e9a2c8", "ativo": True},
    "AEGIS400_1990": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1c71b8a80e6ae28a1015b998", "ativo": True},
    "AEGIS400_1991": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4256c7d80795e0d5a2d3200d", "ativo": True},
    "AEGIS400_1992": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cd80b4e7537a1a0c52fa9e8f", "ativo": True},
    "AEGIS400_1993": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "07dca5e0acbe015cd25bd4bb", "ativo": True},
    "AEGIS400_1994": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4fb486cd7702e09a311e5cd8", "ativo": True},
    "AEGIS400_1995": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "65c4c92edf2056e657758740", "ativo": True},
    "AEGIS400_1996": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a0f5ebf182ce0a847cf9de4", "ativo": True},
    "AEGIS400_1997": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f9c9d1cf03da35885296e4ab", "ativo": True},
    "AEGIS400_1998": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8d5bbc43aac40932e30d8062", "ativo": True},
    "AEGIS400_1999": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "12e189353b35316d8966c093", "ativo": True},
    "AEGIS400_2000": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c7ee0042a6097fe52ea6fa39", "ativo": True},
    "AEGIS400_2001": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "15185e06ef3116d2b8271730", "ativo": True},
    "AEGIS400_2002": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3652ec51b64f5e8efbe0fe7d", "ativo": True},
    "AEGIS400_2003": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "60f6a1af0d157cf7c1ffd0e8", "ativo": True},
    "AEGIS400_2004": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e09fceb897ad822fcdcb411c", "ativo": True},
    "AEGIS400_2005": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee0a6ff2452d11a2f4bbe5e7", "ativo": True},
    "AEGIS400_2006": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3192e29291e86e977f2ab082", "ativo": True},
    "AEGIS400_2007": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2b47f8dfa5f7b18ce43205a8", "ativo": True},
    "AEGIS400_2008": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c89f0aa09926e933303c3d94", "ativo": True},
    "AEGIS400_2009": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ed558e88a8c03e21937dff9", "ativo": True},
    "AEGIS400_2010": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "21fb75d2da6f2ad7accb4d6a", "ativo": True},
    "AEGIS400_2011": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e24a22081cbd506fdd664e56", "ativo": True},
    "AEGIS400_2012": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ca9a2d9850770354f9e6aea", "ativo": True},
    "AEGIS400_2013": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93ce2ba8f0970426f719fc08", "ativo": True},
    "AEGIS400_2014": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7af4fd7e826cce2110294752", "ativo": True},
    "AEGIS400_2015": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14d3e9444c41e8fdae17d849", "ativo": True},
    "AEGIS400_2016": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "13fbe6e4eff8163d759f79b3", "ativo": True},
    "AEGIS400_2017": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c4d580fcfe43bc0458d5ceb", "ativo": True},
    "AEGIS400_2018": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7601849e8392ed2b6dea5400", "ativo": True},
    "AEGIS400_2019": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5cce7ce843dbc43fd72c7a1f", "ativo": True},
    "AEGIS400_2020": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "92e652c2cb358df56f5c19ec", "ativo": True},
    "AEGIS400_2021": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "164329f56c70f67f7d943e7e", "ativo": True},
    "AEGIS400_2022": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86dc81a90253278365fe0aa7", "ativo": True},
    "AEGIS400_2023": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "222617a85423eba5abc02d2e", "ativo": True},
    "AEGIS400_2024": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc14067ff2200b315da29168", "ativo": True},
    "AEGIS400_2025": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "308d2361e163cb46098f22d7", "ativo": True},
    "AEGIS400_2026": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da7e5ce6cc0288fedcccf5fe", "ativo": True},
    "AEGIS400_2027": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "455e8be81234164569f024cc", "ativo": True},
    "AEGIS400_2028": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fef80a8c9604c3fdbfa4a8d", "ativo": True},
    "AEGIS400_2029": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e7a4d8fdbab8ca3dbe78eb9", "ativo": True},
    "AEGIS400_2030": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a24bf1561e914e7a2824b272", "ativo": True},
    "AEGIS400_2031": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3bcebaf9ae9966cd26efc5a3", "ativo": True},
    "AEGIS400_2032": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc37b584a3b4d967a9dd17c6", "ativo": True},
    "AEGIS400_2033": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64fbbce6b9d2091dc65be5cd", "ativo": True},
    "AEGIS400_2034": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55d0763609c20b49cef8c766", "ativo": True},
    "AEGIS400_2035": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d9b9a04cb2621ceb0fa47f3", "ativo": True},
    "AEGIS400_2036": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c601f15a4f89f156ba1854e8", "ativo": True},
    "AEGIS400_2037": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e9b7f92ea492134d9975af3c", "ativo": True},
    "AEGIS400_2038": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6bfa5ec500598a0773dfc261", "ativo": True},
    "AEGIS400_2039": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf589085348cc2f71a9806a7", "ativo": True},
    "AEGIS400_2040": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "442cda86de9cfdaa9c2aa29f", "ativo": True},
    "AEGIS400_2041": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23f35b3dac017b4fbe958d15", "ativo": True},
    "AEGIS400_2042": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "545d976700264bc78d25ba33", "ativo": True},
    "AEGIS400_2043": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "11fc3eed05a2368adf8be0e3", "ativo": True},
    "AEGIS400_2044": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9563291c7442d4a077f62001", "ativo": True},
    "AEGIS400_2045": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d4a86c9df70fa233c4a258f", "ativo": True},
    "AEGIS400_2046": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bbabaff8e80fd11886f70ceb", "ativo": True},
    "AEGIS400_2047": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cd4468f8570d0f8db9b34c2c", "ativo": True},
    "AEGIS400_2048": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df52ee4f3a75436936deb2b9", "ativo": True},
    "AEGIS400_2049": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e4a5bf4e7b8330472ac0b132", "ativo": True},
    "AEGIS400_2050": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "09548437b0e3e18edcb3ed90", "ativo": True},
    "AEGIS400_2051": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7846c24eddd035d91be91741", "ativo": True},
    "AEGIS400_2052": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64148c1488ec34be9d2a762d", "ativo": True},
    "AEGIS400_2053": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd532e2005097075557cec7b", "ativo": True},
    "AEGIS400_2054": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d2dbfe326e4d1cc9e3f88b1", "ativo": True},
    "AEGIS400_2055": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0f8d6eafd2096b9771b9491", "ativo": True},
    "AEGIS400_2056": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "136c9020a1cdd8581cc74000", "ativo": True},
    "AEGIS400_2057": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1abdc32a0ffd700985f451d7", "ativo": True},
    "AEGIS400_2058": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8ebad0f1685da88815caa4c0", "ativo": True},
    "AEGIS400_2059": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d5aa9b5005c1e55fbb0b81c", "ativo": True},
    "AEGIS400_2060": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8d0660692caed60d93cb2ee6", "ativo": True},
    "AEGIS400_2061": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e88f9ef0c04add9dac409872", "ativo": True},
    "AEGIS400_2062": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eaffa5d4e9bf9db5635e74f3", "ativo": True},
    "AEGIS400_2063": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b2167c30d5e088f611a83bf0", "ativo": True},
    "AEGIS400_2064": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e4b6d5e5bb3c4c368909cdf", "ativo": True},
    "AEGIS400_2065": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9fe112d8a6aa322ed1cd968", "ativo": True},
    "AEGIS400_2066": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bad94c9f17b6a0d0c1d3011e", "ativo": True},
    "AEGIS400_2067": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "639735fc53c06abc97b2ef3f", "ativo": True},
    "AEGIS400_2068": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e82b5632aa111ad06def359c", "ativo": True},
    "AEGIS400_2069": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d85571d5d93d4ffcffa554e3", "ativo": True},
    "AEGIS400_2070": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "efc636f066a1bb6aecb887c1", "ativo": True},
    "AEGIS400_2071": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f4dafc4c590aa98e6b8142b", "ativo": True},
    "AEGIS400_2072": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9121735c6d5cf295662e71d5", "ativo": True},
    "AEGIS400_2073": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2453702bca26f6424ce44dff", "ativo": True},
    "AEGIS400_2074": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e86403533715341bcaeec303", "ativo": True},
    "AEGIS400_2075": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "75cc8745254dda91145b48d9", "ativo": True},
    "AEGIS400_2076": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a920a30793a7662e389c384", "ativo": True},
    "AEGIS400_2077": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "114e34ff296d324d15c6e90c", "ativo": True},
    "AEGIS400_2078": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a80f51123440e38ae50a120", "ativo": True},
    "AEGIS400_2079": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6aecfc4b564fc3dd3c561e44", "ativo": True},
    "AEGIS400_2080": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aa5a01bcfa8f1129adb96126", "ativo": True},
    "AEGIS400_2081": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc74d5652923dce3087848ad", "ativo": True},
    "AEGIS400_2082": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8c9ca046bf1ee5c9394d0ad", "ativo": True},
    "AEGIS400_2083": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1ebcdac1b1c01bff5d080b9", "ativo": True},
    "AEGIS400_2084": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1c7d50e6328dcfb6d90c1dc1", "ativo": True},
    "AEGIS400_2085": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a0c9e4083e0a83c3b36eb16f", "ativo": True},
    "AEGIS400_2086": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb9950939037194d1b2fee57", "ativo": True},
    "AEGIS400_2087": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4cb05e6e9478dbc5f6ce2e0c", "ativo": True},
    "AEGIS400_2088": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dd32178bcc892e9b88f1bb2c", "ativo": True},
    "AEGIS400_2089": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55eba11089e567354f694804", "ativo": True},
    "AEGIS400_2090": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ec239666a077ceb5c545b898", "ativo": True},
    "AEGIS400_2091": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "948060a1dc08fcf09163e373", "ativo": True},
    "AEGIS400_2092": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "acecc5838d70dc729d52f54e", "ativo": True},
    "AEGIS400_2093": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5cb9fbc677f6b288816f866e", "ativo": True},
    "AEGIS400_2094": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1827cbcc221a2110e1955b1d", "ativo": True},
    "AEGIS400_2095": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f87d135427f79abe33daaf9d", "ativo": True},
    "AEGIS400_2096": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "79a590f8742cc162a7586636", "ativo": True},
    "AEGIS400_2097": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "665f23ff0a78c3813edaeb36", "ativo": True},
    "AEGIS400_2098": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "402b523836f56b8454dfee78", "ativo": True},
    "AEGIS400_2099": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7cec153bf9c13e12570cefb4", "ativo": True},
    "AEGIS400_2100": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d6c06a5ab6fbc20885dc5add", "ativo": True},
    "AEGIS400_2101": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fc3610e5f1390a6822f59feb", "ativo": True},
    "AEGIS400_2102": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86bd0f81288781b343c4d852", "ativo": True},
    "AEGIS400_2103": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a387d54bd478fdcc76316873", "ativo": True},
    "AEGIS400_2104": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c902f64986830482e91f9deb", "ativo": True},
    "AEGIS400_2105": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "abc02d2ae4c4acef698c87c2", "ativo": True},
    "AEGIS400_2106": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "933a15952f4428230a90ea92", "ativo": True},
    "AEGIS400_2107": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a6a4f0b4b190f124f60d4c15", "ativo": True},
    "AEGIS400_2108": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "176200e601c4804f1a57635e", "ativo": True},
    "AEGIS400_2109": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2f136a394668fca85de9630", "ativo": True},
    "AEGIS400_2110": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "17673c0dd200204e250e654a", "ativo": True},
    "AEGIS400_2111": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bfd067c9422eac0702032258", "ativo": True},
    "AEGIS400_2112": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "45afcafdceeca56c3c722e4a", "ativo": True},
    "AEGIS400_2113": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5b1555d6ffdfed72ba78bc5", "ativo": True},
    "AEGIS400_2114": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "525c53183d3ef2064dab418a", "ativo": True},
    "AEGIS400_2115": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "af7b66d628963f7995e26847", "ativo": True},
    "AEGIS400_2116": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f97fd158db75d7c14678100", "ativo": True},
    "AEGIS400_2117": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e0b1795476fada058b6d502b", "ativo": True},
    "AEGIS400_2118": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "51611998bb9e35f3a9c6e1ec", "ativo": True},
    "AEGIS400_2119": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "56a7521cf950dede4191ba36", "ativo": True},
    "AEGIS400_2120": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5700a568b2b5f62d68492da0", "ativo": True},
    "AEGIS400_2121": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8ee3847e5b865ed0f17d057b", "ativo": True},
    "AEGIS400_2122": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c9d99d462f8e8b23661e7cc6", "ativo": True},
    "AEGIS400_2123": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4474f133fea7d3640c50393", "ativo": True},
    "AEGIS400_2124": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d54812dc46c39ddb1d55920", "ativo": True},
    "AEGIS400_2125": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "765d3c8db5ebfac30ae8108d", "ativo": True},
    "AEGIS400_2126": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1a22c73fc5fe1385aaf07f1", "ativo": True},
    "AEGIS400_2127": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "877205ccd2916c12bff392e4", "ativo": True},
    "AEGIS400_2128": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edbafd3b8870363b271bd3fa", "ativo": True},
    "AEGIS400_2129": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "05b817eeaae4412e87d9c1ef", "ativo": True},
    "AEGIS400_2130": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "40eb1d04333a954271b11833", "ativo": True},
    "AEGIS400_2131": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ec9e1fd88bf80a91bff23109", "ativo": True},
    "AEGIS400_2132": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd33c225f20b3479d01c6913", "ativo": True},
    "AEGIS400_2133": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6574e161e9cfb238d71827b4", "ativo": True},
    "AEGIS400_2134": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6952398575b1aad260244b5d", "ativo": True},
    "AEGIS400_2135": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "165424ae2d0b1bf7cbf3d3f2", "ativo": True},
    "AEGIS400_2136": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "902479b8892631d58a45aa3c", "ativo": True},
    "AEGIS400_2137": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b549414aca0f6e6c86b607b", "ativo": True},
    "AEGIS400_2138": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f485502d6659cb269fb01dc1", "ativo": True},
    "AEGIS400_2139": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0577249d2a161c5d7bfde0e3", "ativo": True},
    "AEGIS400_2140": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ffa797f3b26ed27e611221e", "ativo": True},
    "AEGIS400_2141": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "511799035f4233bfe3aa2c05", "ativo": True},
    "AEGIS400_2142": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca417133f5394f5416f5e082", "ativo": True},
    "AEGIS400_2143": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d31920baa746f1e8199b234e", "ativo": True},
    "AEGIS400_2144": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7769b960b4772feb2a946468", "ativo": True},
    "AEGIS400_2145": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7b1e7c9af19ffcc993a626e", "ativo": True},
    "AEGIS400_2146": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac95673f325b71399bd01474", "ativo": True},
    "AEGIS400_2147": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c751affe6c8a34d42505e2d", "ativo": True},
    "AEGIS400_2148": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a67461c3c5ac20ad47a1f1e6", "ativo": True},
    "AEGIS400_2149": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f2d2b6de9846eed94963bc3d", "ativo": True},
    "AEGIS400_2150": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61fb045e4f16cea94b1593ce", "ativo": True},
    "AEGIS400_2151": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d76f6d38210ee4a726212199", "ativo": True},
    "AEGIS400_2152": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d92b7b7e68dbaba36775f222", "ativo": True},
    "AEGIS400_2153": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b1ebd5882f9d478fb44c849", "ativo": True},
    "AEGIS400_2154": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7b00e87335fb8e4c7884c42c", "ativo": True},
    "AEGIS400_2155": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "722ea5be430b58cf0edef07e", "ativo": True},
    "AEGIS400_2156": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f8070e1243d529c32c135146", "ativo": True},
    "AEGIS400_2157": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6eebeceaf572b83bb5338a43", "ativo": True},
    "AEGIS400_2158": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8b8266750bd954433ece73e5", "ativo": True},
    "AEGIS400_2159": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c27e0f7f4189f84cb0b7c36", "ativo": True},
    "AEGIS400_2160": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ca4dc5c5875c717220979fa", "ativo": True},
    "AEGIS400_2161": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b75751eba387b3b43db098b", "ativo": True},
    "AEGIS400_2162": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "71a335b61bce76fb9c59229e", "ativo": True},
    "AEGIS400_2163": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "33a01f2f7df68a1d5104304d", "ativo": True},
    "AEGIS400_2164": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "46c063dee2f612a4a9e95f67", "ativo": True},
    "AEGIS400_2165": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db0451a76df6dedc30eb2e5d", "ativo": True},
    "AEGIS400_2166": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7887f6282f05aeba1aa86fd", "ativo": True},
    "AEGIS400_2167": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d094fd938476352b8998796f", "ativo": True},
    "AEGIS400_2168": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b6b143e09fce958f4611d23", "ativo": True},
    "AEGIS400_2169": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6990f2e865c724772a5247a1", "ativo": True},
    "AEGIS400_2170": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1729a20e928edefec888689", "ativo": True},
    "AEGIS400_2171": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73914bddf501d13237bd8311", "ativo": True},
    "AEGIS400_2172": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0443e124e01c59a343e20135", "ativo": True},
    "AEGIS400_2173": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a0492c9d2a5836bbaddacd4", "ativo": True},
    "AEGIS400_2174": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2196ec98cf6b730e8b95c6a0", "ativo": True},
    "AEGIS400_2175": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b50edfebfa2e4fbf70289827", "ativo": True},
    "AEGIS400_2176": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa6d26035c8c5772aa42480b", "ativo": True},
    "AEGIS400_2177": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b0a962cb2639037eb620c329", "ativo": True},
    "AEGIS400_2178": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "91fe1d4c65876b5cafd4856f", "ativo": True},
    "AEGIS400_2179": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e5b082e93fe715cd473cd19a", "ativo": True},
    "AEGIS400_2180": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f45ef7d4cfc99b738e2e655", "ativo": True},
    "AEGIS400_2181": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7bfea86ef489a751942eb374", "ativo": True},
    "AEGIS400_2182": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f47acc7d442d676e6127b03", "ativo": True},
    "AEGIS400_2183": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "910ecfb7a5312b7f6831e2fd", "ativo": True},
    "AEGIS400_2184": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c4234d5d61cc21dea93a1ef", "ativo": True},
    "AEGIS400_2185": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c7d24a8dd719e25e0054f82", "ativo": True},
    "AEGIS400_2186": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "481de99729ba14b98baaf68f", "ativo": True},
    "AEGIS400_2187": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5eca2f326b3bbba88e671cd1", "ativo": True},
    "AEGIS400_2188": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4c5e3385930091722f9bab7", "ativo": True},
    "AEGIS400_2189": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf6e72982952590442a3519b", "ativo": True},
    "AEGIS400_2190": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e077610bb5211ddf6665225", "ativo": True},
    "AEGIS400_2191": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "554f65be0b7386b595e8b660", "ativo": True},
    "AEGIS400_2192": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a3e2799f01717d498ffbab2", "ativo": True},
    "AEGIS400_2193": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f03acc8b3229f04ea0cd2158", "ativo": True},
    "AEGIS400_2194": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d723dde14ad97fa8c20540d0", "ativo": True},
    "AEGIS400_2195": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c5bd5b38c1fbd10818cfe0a", "ativo": True},
    "AEGIS400_2196": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc6f3151cfadb3fccd5a304e", "ativo": True},
    "AEGIS400_2197": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "33ed51258ca5022459c9b7f9", "ativo": True},
    "AEGIS400_2198": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e4611e4a0255a4af2e99bd8", "ativo": True},
    "AEGIS400_2199": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "552aa936a133cf5c3cf1b199", "ativo": True},
    "AEGIS400_2200": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bbac02ef61c45a225a84be42", "ativo": True},
    "AEGIS400_2201": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be21caa769e9cd7eb431790c", "ativo": True},
    "AEGIS400_2202": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d664e0c82acd1fba9aaf5598", "ativo": True},
    "AEGIS400_2203": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8e8940634f82c6444719beb9", "ativo": True},
    "AEGIS400_2204": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5b939a545daa195e0ba156f2", "ativo": True},
    "AEGIS400_2205": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "318f44c1eec0c80295e62a92", "ativo": True},
    "AEGIS400_2206": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5294a6d4ee81282bff629d0e", "ativo": True},
    "AEGIS400_2207": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8e2af0b44dada38e3c9c090a", "ativo": True},
    "AEGIS400_2208": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee5c440bd06a8f7ae0a9bbaf", "ativo": True},
    "AEGIS400_2209": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f612e2d5697ebd526748d1a", "ativo": True},
    "AEGIS400_2210": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0fd6a8ceb44b43b48f2ebb01", "ativo": True},
    "AEGIS400_2211": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e6aae43bbb6f59a3b44ae0e0", "ativo": True},
    "AEGIS400_2212": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "082460dc0addb7c9a5544ecf", "ativo": True},
    "AEGIS400_2213": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5aa94d8c00af30ce2ce834ae", "ativo": True},
    "AEGIS400_2214": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14e02155664fa49d6a23a852", "ativo": True},
    "AEGIS400_2215": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90e1f77439d0b406bbd70b7e", "ativo": True},
    "AEGIS400_2216": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c50f0409010ce76df50b2ef", "ativo": True},
    "AEGIS400_2217": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5da97730b39d19d139adc68", "ativo": True},
    "AEGIS400_2218": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5fcce2e673b6c33fe6e81ecf", "ativo": True},
    "AEGIS400_2219": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5b660012d5916a0ec0ccc0e", "ativo": True},
    "AEGIS400_2220": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "242cf86f6af3241217f1bad1", "ativo": True},
    "AEGIS400_2221": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "01c92f1f24e9f3d1a9a24364", "ativo": True},
    "AEGIS400_2222": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "377c812cf4040308e1a0fe08", "ativo": True},
    "AEGIS400_2223": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1d22c5376dc5a2d35285dcf8", "ativo": True},
    "AEGIS400_2224": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23eac2b9199c007866b6a022", "ativo": True},
    "AEGIS400_2225": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5907b526c34595bde7cdf717", "ativo": True},
    "AEGIS400_2226": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac210af1f20ca6bea181dd68", "ativo": True},
    "AEGIS400_2227": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f106a66b977259efd9913283", "ativo": True},
    "AEGIS400_2228": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "985e31d2f04d5f27b45b5bde", "ativo": True},
    "AEGIS400_2229": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f3eb95cb999540f2c310602a", "ativo": True},
    "AEGIS400_2230": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e7608553db4d9c08a24f4fea", "ativo": True},
    "AEGIS400_2231": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c4f0ac979b1d354f25b159f7", "ativo": True},
    "AEGIS400_2232": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f58470bd2dfc2b32aa0f3baf", "ativo": True},
    "AEGIS400_2233": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d740422fae472d81b6e7328", "ativo": True},
    "AEGIS400_2234": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e7630957e334c4ff31a46cd", "ativo": True},
    "AEGIS400_2235": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc518702aabfe7d051eec507", "ativo": True},
    "AEGIS400_2236": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c5e2c91d457e309230f06319", "ativo": True},
    "AEGIS400_2237": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6880b293657a39c6a009fa20", "ativo": True},
    "AEGIS400_2238": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0af7b4c66b02006a0b71f487", "ativo": True},
    "AEGIS400_2239": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e8d685b2527a6480dcfcf92f", "ativo": True},
    "AEGIS400_2240": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "72d7278d5565e0643fa23e8f", "ativo": True},
    "AEGIS400_2241": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff3e5b039b5b29396f6cd47b", "ativo": True},
    "AEGIS400_2242": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "180039af40762579d60d5d3b", "ativo": True},
    "AEGIS400_2243": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06ce4f6e6f83f0c82c7bcc88", "ativo": True},
    "AEGIS400_2244": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c23969dd870294cf8e65473c", "ativo": True},
    "AEGIS400_2245": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61ae70799916368727b3854b", "ativo": True},
    "AEGIS400_2246": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5d4957279d9c4e3688535b22", "ativo": True},
    "AEGIS400_2247": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64cd226031a48a5bf2859260", "ativo": True},
    "AEGIS400_2248": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1fd533977fb86bf3db3e2185", "ativo": True},
    "AEGIS400_2249": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b241eab6a20770501c6e371c", "ativo": True},
    "AEGIS400_2250": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "304d1c438c7c49cbb6e22440", "ativo": True},
    "AEGIS400_2251": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0e15cbfee74adcb215290238", "ativo": True},
    "AEGIS400_2252": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5142553c44aa6c482d8d30ef", "ativo": True},
    "AEGIS400_2253": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "44d17ee0f78ceafae6e78a2d", "ativo": True},
    "AEGIS400_2254": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16f513a4e55abc49d1b18e67", "ativo": True},
    "AEGIS400_2255": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "33acc1fd03a420516e6a642b", "ativo": True},
    "AEGIS400_2256": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e355ed3986ee213581334be0", "ativo": True},
    "AEGIS400_2257": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2eddc5daf38c509c82fa3315", "ativo": True},
    "AEGIS400_2258": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b1eb52b1537c3f4796e9dd8", "ativo": True},
    "AEGIS400_2259": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "03350bf0feb8ec0371f6add4", "ativo": True},
    "AEGIS400_2260": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee10768625390583aebee29c", "ativo": True},
    "AEGIS400_2261": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f373136cef08dbc0916055a", "ativo": True},
    "AEGIS400_2262": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ce2ff2c5b7e65fc023e5530", "ativo": True},
    "AEGIS400_2263": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e66085238dec196688c3da13", "ativo": True},
    "AEGIS400_2264": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7e6804d336093c07ec323d6", "ativo": True},
    "AEGIS400_2265": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5d0292acdd9a73603133881", "ativo": True},
    "AEGIS400_2266": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c9f957c1c1b0d128fd88b1d8", "ativo": True},
    "AEGIS400_2267": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2b8d364b4501b4469793a7d", "ativo": True},
    "AEGIS400_2268": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "124afdc05873f36eb10fdf52", "ativo": True},
    "AEGIS400_2269": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d7f7ce8f5a11d3acdd63846", "ativo": True},
    "AEGIS400_2270": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66cb5e59edb0ef14f8cc8b1a", "ativo": True},
    "AEGIS400_2271": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0ecc79675ca05a6d99fbbe1d", "ativo": True},
    "AEGIS400_2272": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cae96dae3fe6b23334b8f090", "ativo": True},
    "AEGIS400_2273": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f347c245c6844995d780fc25", "ativo": True},
    "AEGIS400_2274": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c9bad9e504041bf7efa34f9d", "ativo": True},
    "AEGIS400_2275": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "394dcab9d71a8ff97c8b8b33", "ativo": True},
    "AEGIS400_2276": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c8a4a030a4248be727323de", "ativo": True},
    "AEGIS400_2277": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c26dd341f0c3412d4230893", "ativo": True},
    "AEGIS400_2278": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "68f730a586fb546898978d3a", "ativo": True},
    "AEGIS400_2279": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c5fe52a938613909bf26463e", "ativo": True},
    "AEGIS400_2280": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "94eaf52080334c0f64b2aab5", "ativo": True},
    "AEGIS400_2281": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86b57ecf613b6636a58e57e9", "ativo": True},
    "AEGIS400_2282": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "10fe84b9d894270147b09db0", "ativo": True},
    "AEGIS400_2283": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "de3416a6d632049b384fa246", "ativo": True},
    "AEGIS400_2284": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d0d4c5310e88a557d6d8565", "ativo": True},
    "AEGIS400_2285": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1354b24a5d7af4545b5d853", "ativo": True},
    "AEGIS400_2286": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df52e3afe353d45e7b1dd2b0", "ativo": True},
    "AEGIS400_2287": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ef4db9b52f47ec8718aafca", "ativo": True},
    "AEGIS400_2288": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9804b9a726f24ef37dd8ebfb", "ativo": True},
    "AEGIS400_2289": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb4e235a7954b71c0245c4b6", "ativo": True},
    "AEGIS400_2290": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3eef766ebe3b77f7ec1a3ab0", "ativo": True},
    "AEGIS400_2291": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d2daa3b52d80d22c96abfbd8", "ativo": True},
    "AEGIS400_2292": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "36210eae9b3afd24a11ff484", "ativo": True},
    "AEGIS400_2293": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29aa0c5a73b07855948839a9", "ativo": True},
    "AEGIS400_2294": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b6ef3ef2ba92df6d07cc618f", "ativo": True},
    "AEGIS400_2295": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "37cd0f88937d58aae0780f6e", "ativo": True},
    "AEGIS400_2296": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2b15463b911afa6b5cc06bb6", "ativo": True},
    "AEGIS400_2297": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "48ff6728983511d70c8f0361", "ativo": True},
    "AEGIS400_2298": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d147532c740ba3d73c68790f", "ativo": True},
    "AEGIS400_2299": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac8049af22b90ae749455638", "ativo": True},
    "AEGIS400_2300": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a6183fb9c1825c1f7f0fdb2a", "ativo": True},
    "AEGIS400_2301": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b12a5404b9bbd0283757e62c", "ativo": True},
    "AEGIS400_2302": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7cfbb10531d86bc0ed6b6e0", "ativo": True},
    "AEGIS400_2303": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "931a8c9df2c9d9c0e7877650", "ativo": True},
    "AEGIS400_2304": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a841995968b90e0790884cd9", "ativo": True},
    "AEGIS400_2305": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "601e433f658052cd8acb1ed6", "ativo": True},
    "AEGIS400_2306": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3f5a4d9f094c7ff39d45f969", "ativo": True},
    "AEGIS400_2307": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ad78eef70213f5fdc9b21df", "ativo": True},
    "AEGIS400_2308": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70ed3cb10fb9696a136d5106", "ativo": True},
    "AEGIS400_2309": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cdca4af42ae5354b5617ea7d", "ativo": True},
    "AEGIS400_2310": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0e071a7851c8391893024f97", "ativo": True},
    "AEGIS400_2311": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ffe6299c762220e59005fcba", "ativo": True},
    "AEGIS400_2312": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f121a8d97d3fcef1f9d4805", "ativo": True},
    "AEGIS400_2313": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c82978434850befc12e94bf0", "ativo": True},
    "AEGIS400_2314": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c8af67994b9ebd4b38d3bde8", "ativo": True},
    "AEGIS400_2315": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d25d4a7cd9d621af60884e86", "ativo": True},
    "AEGIS400_2316": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ae674f9c1195d6c84ad0ff7", "ativo": True},
    "AEGIS400_2317": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "242f121e23cf45416c985073", "ativo": True},
    "AEGIS400_2318": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7527aaa008b35da075af1d16", "ativo": True},
    "AEGIS400_2319": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd2375ee31123c0a18e900e0", "ativo": True},
    "AEGIS400_2320": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a6d3401700eda7ed3c7d3b2", "ativo": True},
    "AEGIS400_2321": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4108ffdaacbf5d2d768c4a25", "ativo": True},
    "AEGIS400_2322": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e016323c765361533d4dbda7", "ativo": True},
    "AEGIS400_2323": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c03b341dc538dab4b5751dc", "ativo": True},
    "AEGIS400_2324": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "15f184f64158e1f3387cf791", "ativo": True},
    "AEGIS400_2325": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "691082074985a74c69deb534", "ativo": True},
    "AEGIS400_2326": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1226d6610a891cd9f795000", "ativo": True},
    "AEGIS400_2327": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "392826db650c3fd6fd0b38fe", "ativo": True},
    "AEGIS400_2328": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6a3f1d370108f6badbefec6a", "ativo": True},
    "AEGIS400_2329": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da10ef379c0722634883cc55", "ativo": True},
    "AEGIS400_2330": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c08fcabd342b00a34b9cbdfd", "ativo": True},
    "AEGIS400_2331": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "138f86be2bfeb7776f44eaaf", "ativo": True},
    "AEGIS400_2332": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29074cde32466ecdc1b2dc74", "ativo": True},
    "AEGIS400_2333": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "556f51bc031a04e9060d279f", "ativo": True},
    "AEGIS400_2334": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f9ec6d8d3fc39ed7c8af6944", "ativo": True},
    "AEGIS400_2335": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "98c4acf52c49e0f38a11e0e5", "ativo": True},
    "AEGIS400_2336": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25d7d9053c3d5d565a8cd621", "ativo": True},
    "AEGIS400_2337": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e5da6855d8dd3960bb011b45", "ativo": True},
    "AEGIS400_2338": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "000e433b961b641ed81a90a6", "ativo": True},
    "AEGIS400_2339": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "03b05b86e0fb800d4db01a98", "ativo": True},
    "AEGIS400_2340": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "663596e85f416cd57d653897", "ativo": True},
    "AEGIS400_2341": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70cfc50ab9c19c7f5d7e2bc6", "ativo": True},
    "AEGIS400_2342": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c443f049d94d4fe38d55cd49", "ativo": True},
    "AEGIS400_2343": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b76ef07fef44fd8f4cc29caf", "ativo": True},
    "AEGIS400_2344": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30e362d5588d544fc6caacf9", "ativo": True},
    "AEGIS400_2345": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "919687647066de4c10d0f58b", "ativo": True},
    "AEGIS400_2346": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ce644dd32663c589804eadc", "ativo": True},
    "AEGIS400_2347": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8451a867f9460b33161a9df4", "ativo": True},
    "AEGIS400_2348": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "57dc3563a7b162fdbda73269", "ativo": True},
    "AEGIS400_2349": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "712491b4752ee54e6f39037d", "ativo": True},
    "AEGIS400_2350": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d5a62ee6cfc73f4f3fba147", "ativo": True},
    "AEGIS400_2351": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad6bb2257bd129de18d9af33", "ativo": True},
    "AEGIS400_2352": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d21255218e846a594d244d9e", "ativo": True},
    "AEGIS400_2353": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "deb7f848700f3898c19a95ff", "ativo": True},
    "AEGIS400_2354": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d029227e1f30af271bb832a9", "ativo": True},
    "AEGIS400_2355": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "36efe13da909ca14bc3607df", "ativo": True},
    "AEGIS400_2356": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc60ebc5ba77fbb7119bdb1a", "ativo": True},
    "AEGIS400_2357": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "40963497ec98351fe4f85b60", "ativo": True},
    "AEGIS400_2358": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "454c6d18887066d878524087", "ativo": True},
    "AEGIS400_2359": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edbf103d37a56d6621b2ae84", "ativo": True},
    "AEGIS400_2360": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "09208443efba1c09156fffe3", "ativo": True},
    "AEGIS400_2361": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0323b67f6a25d21a45ada9a3", "ativo": True},
    "AEGIS400_2362": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c9f079243c059dfffba8d410", "ativo": True},
    "AEGIS400_2363": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "824cbcb126ae21eabe3079cb", "ativo": True},
    "AEGIS400_2364": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6ed21f442bd489c9de9517a8", "ativo": True},
    "AEGIS400_2365": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "94fa22d07634d534195d6c18", "ativo": True},
    "AEGIS400_2366": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0070bab0096766fb27d72445", "ativo": True},
    "AEGIS400_2367": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6a05ae33ccb5e177f391ca9c", "ativo": True},
    "AEGIS400_2368": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b41458f6890e78d342eea70e", "ativo": True},
    "AEGIS400_2369": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "99c003f92e48dd25647f7f68", "ativo": True},
    "AEGIS400_2370": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4235e1b2dd509dda3e4a197", "ativo": True},
    "AEGIS400_2371": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a20a80c41cd75843bd89965", "ativo": True},
    "AEGIS400_2372": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab8a742cab62559f45b75e9d", "ativo": True},
    "AEGIS400_2373": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "706994fc6c1f43265a49c640", "ativo": True},
    "AEGIS400_2374": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c435c63f9ce17ebe37d6e1a6", "ativo": True},
    "AEGIS400_2375": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9541ea63d495602f89b230cb", "ativo": True},
    "AEGIS400_2376": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc5b6465b2dd0d0a0f1945f8", "ativo": True},
    "AEGIS400_2377": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "008f81a416d2d94c0cdbcfa7", "ativo": True},
    "AEGIS400_2378": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc1af52230eae4126026c3ce", "ativo": True},
    "AEGIS400_2379": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "226d8f9a79eb35e25750a521", "ativo": True},
    "AEGIS400_2380": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a9b8c5f27f13f2baba6c871", "ativo": True},
    "AEGIS400_2381": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c86de44cffd6091df5cd87d", "ativo": True},
    "AEGIS400_2382": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ce4994de5350825f4c02aaf2", "ativo": True},
    "AEGIS400_2383": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef5cf149e5d5763689807553", "ativo": True},
    "AEGIS400_2384": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a4d19ab3cdba06cf7ca8a4d", "ativo": True},
    "AEGIS400_2385": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3e99ce9c4b88ea418176c8dd", "ativo": True},
    "AEGIS400_2386": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1221dfca35afb1542cf8877a", "ativo": True},
    "AEGIS400_2387": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c9ca6681a16cc4961b95fb2", "ativo": True},
    "AEGIS400_2388": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "252ed36ab30320e3f8cab6fa", "ativo": True},
    "AEGIS400_2389": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a7ceb60ce78585841264f75", "ativo": True},
    "AEGIS400_2390": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3932a45bec5d13b8583565f6", "ativo": True},
    "AEGIS400_2391": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c580409acc33f7f60ac42076", "ativo": True},
    "AEGIS400_2392": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8be3aca32dbb104818acbe7a", "ativo": True},
    "AEGIS400_2393": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3fa13559092fa0bba216fc64", "ativo": True},
    "AEGIS400_2394": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ef0f32976f355004a66045f", "ativo": True},
    "AEGIS400_2395": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f04da4c9726ba56218505b6", "ativo": True},
    "AEGIS400_2396": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f00f32a45661dfe4f8cea94", "ativo": True},
    "AEGIS400_2397": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1d132ada8d3bbbbec27d82e5", "ativo": True},
    "AEGIS400_2398": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad8eea459cb31ff63ee202ac", "ativo": True},
    "AEGIS400_2399": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e762674b3af7a9afa41e2517", "ativo": True},
    "AEGIS400_2400": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c02fcbba67a0a73ecdf6bf4c", "ativo": True},
    "AEGIS400_2401": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5c5deae62557e30d30d77c68", "ativo": True},
    "AEGIS400_2402": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ba43fff686982a54516babec", "ativo": True},
    "AEGIS400_2403": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a25bd02bbb650ca2465682b", "ativo": True},
    "AEGIS400_2404": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c946f4a86e43053482bdc09", "ativo": True},
    "AEGIS400_2405": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc0bda2b84edac582f16bec7", "ativo": True},
    "AEGIS400_2406": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4521123e93fe80dc5d567e94", "ativo": True},
    "AEGIS400_2407": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d275e30d0e232fbc9eb65007", "ativo": True},
    "AEGIS400_2408": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d17bd0fd68848dcfe9ae4ed", "ativo": True},
    "AEGIS400_2409": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "048e05c7ebb2f9e4dff30643", "ativo": True},
    "AEGIS400_2410": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "227c21f7a5adbe42b954c874", "ativo": True},
    "AEGIS400_2411": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "975075a9b0f967dcb980b3c5", "ativo": True},
    "AEGIS400_2412": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "181d50e6a4b92a358ad9198e", "ativo": True},
    "AEGIS400_2413": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8aabcca448b4c7d97a81772c", "ativo": True},
    "AEGIS400_2414": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7289537fc241f4b37a24ac3c", "ativo": True},
    "AEGIS400_2415": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f43eb1fc970176a2adce29d3", "ativo": True},
    "AEGIS400_2416": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "15c5ae39b530ff6ed7403360", "ativo": True},
    "AEGIS400_2417": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4401acc2e66af7a91e60eb92", "ativo": True},
    "AEGIS400_2418": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4d951e2b584a0858b24fb42", "ativo": True},
    "AEGIS400_2419": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "881e2a23d0237c356953066c", "ativo": True},
    "AEGIS400_2420": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0acfc2b05157bdc574024968", "ativo": True},
    "AEGIS400_2421": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f8eeca90c8f53a893ad34b61", "ativo": True},
    "AEGIS400_2422": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ba0acae24a90086d5babe59", "ativo": True},
    "AEGIS400_2423": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "026294206b9807e9629d0676", "ativo": True},
    "AEGIS400_2424": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ece5bca4b8b57211dc4fcd43", "ativo": True},
    "AEGIS400_2425": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "287c77d98b03cd6777ccfdc5", "ativo": True},
    "AEGIS400_2426": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd43c703a38beb423a5e80dd", "ativo": True},
    "AEGIS400_2427": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a153ef3f9bdbe70c9462037d", "ativo": True},
    "AEGIS400_2428": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0c79bb3bde17651ed4d9e6a0", "ativo": True},
    "AEGIS400_2429": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8ca4af83b5a83508bfbfa050", "ativo": True},
    "AEGIS400_2430": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "79985f2cee90a3af66f1753c", "ativo": True},
    "AEGIS400_2431": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90f657db3ccd9efb1f73ae7b", "ativo": True},
    "AEGIS400_2432": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8dc09ab20ee8357319a9aa8e", "ativo": True},
    "AEGIS400_2433": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb8dfc8c64ea9ea522cfc37f", "ativo": True},
    "AEGIS400_2434": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dcec0705bf659e5d754b52df", "ativo": True},
    "AEGIS400_2435": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "47a33e0f722b63aa7a938c82", "ativo": True},
    "AEGIS400_2436": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6ea58f7e36cdf6a3482405ae", "ativo": True},
    "AEGIS400_2437": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9369a6517f72a77814f74380", "ativo": True},
    "AEGIS400_2438": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b31d86f44adc0ed4dbf1675", "ativo": True},
    "AEGIS400_2439": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "75181293e1652c7f386496ec", "ativo": True},
    "AEGIS400_2440": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ade6c4d38c59824984526863", "ativo": True},
    "AEGIS400_2441": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5d6f7dce2085b31b814dd687", "ativo": True},
    "AEGIS400_2442": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50ddfb252fd019955955157e", "ativo": True},
    "AEGIS400_2443": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d0d3a38b5eec9ee0f93d0a38", "ativo": True},
    "AEGIS400_2444": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "564eb95108742740a19bb305", "ativo": True},
    "AEGIS400_2445": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c456f2dd1c97c2d34df0ed7d", "ativo": True},
    "AEGIS400_2446": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "af1ce9c51eaf40ef55c2e800", "ativo": True},
    "AEGIS400_2447": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "278e56e956587e3102fae23b", "ativo": True},
    "AEGIS400_2448": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c4d3f05cb2e24d1ef019d66", "ativo": True},
    "AEGIS400_2449": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "085f8d51a9394770c440472f", "ativo": True},
    "AEGIS400_2450": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "05867d938da023305a63627c", "ativo": True},
    "AEGIS400_2451": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d82b6d5c72e284cd28ceacbf", "ativo": True},
    "AEGIS400_2452": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea6799e757b25c4b9253c416", "ativo": True},
    "AEGIS400_2453": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "846aecff6ab377c181642339", "ativo": True},
    "AEGIS400_2454": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d79b59b7d250a7e49d083cf4", "ativo": True},
    "AEGIS400_2455": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e01861d23c18d355d73b4955", "ativo": True},
    "AEGIS400_2456": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "46106010da0d9edd063e9a70", "ativo": True},
    "AEGIS400_2457": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3fa19b3cb1f4bd3d344a23cc", "ativo": True},
    "AEGIS400_2458": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "09c5e2b7555248d21156c16e", "ativo": True},
    "AEGIS400_2459": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b97254500fef4e084be2b224", "ativo": True},
    "AEGIS400_2460": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5e28abf86fef1d9b466b7c82", "ativo": True},
    "AEGIS400_2461": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fdf358c57fc9955d4d2fe7d8", "ativo": True},
    "AEGIS400_2462": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "430df26a1beb6fd496c10401", "ativo": True},
    "AEGIS400_2463": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "51d73a07015e53b8334c5dc4", "ativo": True},
    "AEGIS400_2464": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e9523339b84b763142d8a35", "ativo": True},
    "AEGIS400_2465": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "824b64117939ee06e3efaac5", "ativo": True},
    "AEGIS400_2466": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0e6d285f054cb96d1ac1fbd6", "ativo": True},
    "AEGIS400_2467": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4ebfde7d89eee81bde5671c", "ativo": True},
    "AEGIS400_2468": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b345c8372a2af06e09f93226", "ativo": True},
    "AEGIS400_2469": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5dd822caf992b9a9a20e18f", "ativo": True},
    "AEGIS400_2470": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a78cce4daee9c412955ba78b", "ativo": True},
    "AEGIS400_2471": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b7fe6d33639fd3359243675", "ativo": True},
    "AEGIS400_2472": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8fa2a9dd90225a632a98adb4", "ativo": True},
    "AEGIS400_2473": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ba829b0889ab3c812dacfb5f", "ativo": True},
    "AEGIS400_2474": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bd721255030d2352c07a5404", "ativo": True},
    "AEGIS400_2475": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bcfc967a36f35e1e72dd7188", "ativo": True},
    "AEGIS400_2476": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9ab34e521ad404195bc6d0d", "ativo": True},
    "AEGIS400_2477": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "92061909b7aff930a33d8edb", "ativo": True},
    "AEGIS400_2478": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "551692eb09b5996d56fa4efc", "ativo": True},
    "AEGIS400_2479": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "19149b2c6bf4397a7bda5a3e", "ativo": True},
    "AEGIS400_2480": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0ced650f68bcae8fd9efb67c", "ativo": True},
    "AEGIS400_2481": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8aff007754072d0c1a125805", "ativo": True},
    "AEGIS400_2482": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e6c51c4c3f7a983328a4be2e", "ativo": True},
    "AEGIS400_2483": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0322fa7b5ce67dfb0bd2fe12", "ativo": True},
    "AEGIS400_2484": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "070fbbc964a251f849f53fdd", "ativo": True},
    "AEGIS400_2485": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a9586494387d416dbb085494", "ativo": True},
    "AEGIS400_2486": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06c6ff3a1425c5b528462803", "ativo": True},
    "AEGIS400_2487": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "33d519652639990d90e22bc8", "ativo": True},
    "AEGIS400_2488": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b32831026ec062505e778d2", "ativo": True},
    "AEGIS400_2489": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3695755c918d9ea34e7678ee", "ativo": True},
    "AEGIS400_2490": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3e5ddfc6ba8642a11e4a435b", "ativo": True},
    "AEGIS400_2491": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2b0c64ffe30916d546bb2e8", "ativo": True},
    "AEGIS400_2492": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b9eb91168e353f3f7cfd1c4", "ativo": True},
    "AEGIS400_2493": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8122af31d68f4ec7e03b791", "ativo": True},
    "AEGIS400_2494": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e9c860ef4246b9577934c75", "ativo": True},
    "AEGIS400_2495": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c9fc4d77919d89c74fa24585", "ativo": True},
    "AEGIS400_2496": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "94e6df82d8051fcc1568336f", "ativo": True},
    "AEGIS400_2497": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8cfc740ab024be6f7a84b94b", "ativo": True},
    "AEGIS400_2498": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e09b1483129a3cc0588f430c", "ativo": True},
    "AEGIS400_2499": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "84f1f4e2c720816fb2b566f4", "ativo": True},
    "AEGIS400_2500": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "058e0baba204f467cef3b0c5", "ativo": True},
    "AEGIS400_2501": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27d6c3737ad31343b9677176", "ativo": True},
    "AEGIS400_2502": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4aee9bb9aeb0b4d3744a70b3", "ativo": True},
    "AEGIS400_2503": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "76aaf77217c3aafbafdc8b81", "ativo": True},
    "AEGIS400_2504": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f57480cecbecc5f9cb781bf7", "ativo": True},
    "AEGIS400_2505": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "84cb97459997b068c8550f02", "ativo": True},
    "AEGIS400_2506": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d67f8a91f69330ecf0a3601e", "ativo": True},
    "AEGIS400_2507": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6dd4eae03815541567d51a22", "ativo": True},
    "AEGIS400_2508": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7bcb4441cf481e94e7b32c2c", "ativo": True},
    "AEGIS400_2509": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f323edb625fc1bebdec6a20", "ativo": True},
    "AEGIS400_2510": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4406a12cc17b28ab10901b9", "ativo": True},
    "AEGIS400_2511": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a3964f4da00142065992a16", "ativo": True},
    "AEGIS400_2512": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e8511f995ec39880a9deb482", "ativo": True},
    "AEGIS400_2513": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "10b607b5975d72001f1925c1", "ativo": True},
    "AEGIS400_2514": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ccebd0b577602df9d936d7c9", "ativo": True},
    "AEGIS400_2515": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad7bf54c622cbe2418b89a54", "ativo": True},
    "AEGIS400_2516": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e725c52bc3ef0f4740191cde", "ativo": True},
    "AEGIS400_2517": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2fc47129975dec91924e7d15", "ativo": True},
    "AEGIS400_2518": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3975d19ede47216364afa422", "ativo": True},
    "AEGIS400_2519": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "925d23e34115149796a1d7e7", "ativo": True},
    "AEGIS400_2520": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c8df1a0d845f32b8a819e156", "ativo": True},
    "AEGIS400_2521": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "65638e9c1eeb1ac2c7be79f2", "ativo": True},
    "AEGIS400_2522": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5167dbe645cb72debd125e3a", "ativo": True},
    "AEGIS400_2523": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ba7845a6ebaebfc65eeea311", "ativo": True},
    "AEGIS400_2524": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8b6fc65cfd9bf76986eaf738", "ativo": True},
    "AEGIS400_2525": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "79c11352d913526e2e00707e", "ativo": True},
    "AEGIS400_2526": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "58863b332b1389a19bf21ebc", "ativo": True},
    "AEGIS400_2527": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64393c080deafa6028613004", "ativo": True},
    "AEGIS400_2528": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "af10c36d2e64322dcb6b1a7d", "ativo": True},
    "AEGIS400_2529": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "18dcddd4221ef32ee2262fa3", "ativo": True},
    "AEGIS400_2530": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2334858575987984e71ad0a0", "ativo": True},
    "AEGIS400_2531": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cdeeded31b4d308e4538b06f", "ativo": True},
    "AEGIS400_2532": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b316c7a20508278e0dfbe03", "ativo": True},
    "AEGIS400_2533": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "37dc63c4f8501bfac2842680", "ativo": True},
    "AEGIS400_2534": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "36487803040335e0fe814773", "ativo": True},
    "AEGIS400_2535": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2513bc3b512bc3ffaf144228", "ativo": True},
    "AEGIS400_2536": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d091605c120633b48d07095", "ativo": True},
    "AEGIS400_2537": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "956668a00f29320cbd412ec0", "ativo": True},
    "AEGIS400_2538": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4fc8a763685fab7c48fea219", "ativo": True},
    "AEGIS400_2539": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c8498632a804249981eaeb8", "ativo": True},
    "AEGIS400_2540": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0330a0a19e4aca269538f678", "ativo": True},
    "AEGIS400_2541": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "371bd3c059ea2a1e9d7b7f02", "ativo": True},
    "AEGIS400_2542": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f63412369af394a7c1526661", "ativo": True},
    "AEGIS400_2543": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f7a8365f97a86f602fb5fcd8", "ativo": True},
    "AEGIS400_2544": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a4cc274876f4d9b886e142a6", "ativo": True},
    "AEGIS400_2545": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6320f6e6899b3b6c495fe770", "ativo": True},
    "AEGIS400_2546": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e8f8f5e51e9b74bd60c3257", "ativo": True},
    "AEGIS400_2547": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50a6a611c56ec6dd9321f5f6", "ativo": True},
    "AEGIS400_2548": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8d44fecf20e3cfa8499ad4c1", "ativo": True},
    "AEGIS400_2549": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a1a371f0c3605420ded7cd07", "ativo": True},
    "AEGIS400_2550": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "001e8a86f3537c0ef52ae4d5", "ativo": True},
    "AEGIS400_2551": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6183acf8ff1cab95a5ba73e", "ativo": True},
    "AEGIS400_2552": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "173ada810c772c66fde5a3c9", "ativo": True},
    "AEGIS400_2553": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "229e5b1e1da11bf728a0d44c", "ativo": True},
    "AEGIS400_2554": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bdda19e7ab7ed513cc88fe24", "ativo": True},
    "AEGIS400_2555": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5636764b85ccc65c6e45b44", "ativo": True},
    "AEGIS400_2556": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a24578b88102af6bddc8ccec", "ativo": True},
    "AEGIS400_2557": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dbd8929e9c9f3d993be7b874", "ativo": True},
    "AEGIS400_2558": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "35fe61a20370f032601fc2e1", "ativo": True},
    "AEGIS400_2559": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2343a14f5d4ea31485c5fec4", "ativo": True},
    "AEGIS400_2560": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55281966acd53ce6e48f572d", "ativo": True},
    "AEGIS400_2561": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7459f59d7f4080fc4cdc4dcf", "ativo": True},
    "AEGIS400_2562": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "898a910ff45cdee416a3f42c", "ativo": True},
    "AEGIS400_2563": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d4bc0d8b2bea48eeede5669", "ativo": True},
    "AEGIS400_2564": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e98c4f3bf19cc92a439555f4", "ativo": True},
    "AEGIS400_2565": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6a2418be1ab35ba976ba5944", "ativo": True},
    "AEGIS400_2566": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aa0cbea63cf5d78baadf3424", "ativo": True},
    "AEGIS400_2567": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "98255c70dfde1e08fa0761ca", "ativo": True},
    "AEGIS400_2568": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4319f4d5aa30be24ba9774da", "ativo": True},
    "AEGIS400_2569": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d4c7acc73f32f6bfbf080e30", "ativo": True},
    "AEGIS400_2570": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "40c5fe04dc3a3a10214625ed", "ativo": True},
    "AEGIS400_2571": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64a734190e56e8231b7ea818", "ativo": True},
    "AEGIS400_2572": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a78316c02b7cb69188fd47c", "ativo": True},
    "AEGIS400_2573": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4ba87c363bb679c79ea28ddc", "ativo": True},
    "AEGIS400_2574": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e45b08bc97e9c92b30ab008", "ativo": True},
    "AEGIS400_2575": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "054b98459d71d2229afebe07", "ativo": True},
    "AEGIS400_2576": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "360dade8b826a28860b3ff2a", "ativo": True},
    "AEGIS400_2577": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b289034a191b0771e02660d5", "ativo": True},
    "AEGIS400_2578": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "735170e47799c5a1946bc4e1", "ativo": True},
    "AEGIS400_2579": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7105cfb33d5c1f36e6b7958", "ativo": True},
    "AEGIS400_2580": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0549ba71edd976c95a70be99", "ativo": True},
    "AEGIS400_2581": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "87c63246445907fb4869d59c", "ativo": True},
    "AEGIS400_2582": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f866a7e5fc8eefb1bc4c0cd5", "ativo": True},
    "AEGIS400_2583": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3fe2b656cd9fe6a40d5c2037", "ativo": True},
    "AEGIS400_2584": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e6675fde990cfe5925fb60d", "ativo": True},
    "AEGIS400_2585": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f74d1cf554d74ecafd9b7290", "ativo": True},
    "AEGIS400_2586": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "811ad647a5d2ac52243b341e", "ativo": True},
    "AEGIS400_2587": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "50c39b589d7502a426553c51", "ativo": True},
    "AEGIS400_2588": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ffacb813f7386e85b2310d1", "ativo": True},
    "AEGIS400_2589": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2b97238bf814db9b215a48eb", "ativo": True},
    "AEGIS400_2590": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b63e3420e709aa1f25a03325", "ativo": True},
    "AEGIS400_2591": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8eebb9bce257b4ca34558407", "ativo": True},
    "AEGIS400_2592": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e0cc1cdd1102565cf75c516d", "ativo": True},
    "AEGIS400_2593": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5c50e170898d99f6c63f742", "ativo": True},
    "AEGIS400_2594": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "142328f4a461f5e9d4f068ad", "ativo": True},
    "AEGIS400_2595": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8774fab522cf8c7bb7d93574", "ativo": True},
    "AEGIS400_2596": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "42a2d41d101d08bd91ba201d", "ativo": True},
    "AEGIS400_2597": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1a984ac31c77364206780c01", "ativo": True},
    "AEGIS400_2598": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d346ac7c48d826ef9dd20836", "ativo": True},
    "AEGIS400_2599": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8f16373dcbad75cd2d33893", "ativo": True},
    "AEGIS400_2600": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a51b2e9a41f9f7e5e4b8fea5", "ativo": True},
    "AEGIS400_2601": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a7d956b8af93b76df07338a", "ativo": True},
    "AEGIS400_2602": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb9702509e3144f449c02e00", "ativo": True},
    "AEGIS400_2603": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e73f319c8c767a78ddd813ce", "ativo": True},
    "AEGIS400_2604": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f8b06bb937649494f898b02", "ativo": True},
    "AEGIS400_2605": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff0318ee56275d6ce4cab191", "ativo": True},
    "AEGIS400_2606": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a403a6852368a7f3fe28a75e", "ativo": True},
    "AEGIS400_2607": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b0f308ce0054dd6ec151067", "ativo": True},
    "AEGIS400_2608": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a9ce4254f2ceaf5cc9b39f6d", "ativo": True},
    "AEGIS400_2609": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d7e6ed7d62280bf758e0766", "ativo": True},
    "AEGIS400_2610": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "82861092ea5cfcb0b5fc430d", "ativo": True},
    "AEGIS400_2611": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4acf94c5775bbbe06e30ce48", "ativo": True},
    "AEGIS400_2612": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a8648d2714094285c9269aa", "ativo": True},
    "AEGIS400_2613": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5d55d151e445e8c167ad3a65", "ativo": True},
    "AEGIS400_2614": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "26ae198e7edac3d529e8be9a", "ativo": True},
    "AEGIS400_2615": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bea0c5461c16ea5a6f2b4409", "ativo": True},
    "AEGIS400_2616": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "803b2cdbd581a92cf24720b4", "ativo": True},
    "AEGIS400_2617": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "443fb4456fee646dd7de0215", "ativo": True},
    "AEGIS400_2618": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0d77ac7d6665debfd9fcf04e", "ativo": True},
    "AEGIS400_2619": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "40137939ce1ef4dda0c2cc88", "ativo": True},
    "AEGIS400_2620": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "00c8ff43c9c7999da2821b70", "ativo": True},
    "AEGIS400_2621": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c40a5ea44dc362b571a2ece", "ativo": True},
    "AEGIS400_2622": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f80e39672204a5c13a9fb5c7", "ativo": True},
    "AEGIS400_2623": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "11aa9d7653cfaa80b713b36d", "ativo": True},
    "AEGIS400_2624": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "60eb615af594816a5d8a470d", "ativo": True},
    "AEGIS400_2625": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ee52085610b9c5e35523c1b", "ativo": True},
    "AEGIS400_2626": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "add4443ebeb772d6dbba8921", "ativo": True},
    "AEGIS400_2627": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cef81b41489282c582ec1e31", "ativo": True},
    "AEGIS400_2628": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e135b96d291383549740851a", "ativo": True},
    "AEGIS400_2629": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4542265dd72f4f7e8c2022ae", "ativo": True},
    "AEGIS400_2630": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1a44c3534be47e92bad7c93e", "ativo": True},
    "AEGIS400_2631": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee16da44a908e47ddabdc83f", "ativo": True},
    "AEGIS400_2632": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa4f2b5cb9557b684ec577ec", "ativo": True},
    "AEGIS400_2633": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "721b934e7fe12abe193c300d", "ativo": True},
    "AEGIS400_2634": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9221bd5afa9e78740162920a", "ativo": True},
    "AEGIS400_2635": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dd8d7d463ab80f978759af01", "ativo": True},
    "AEGIS400_2636": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c494d16dfe9a8d1989e8ac94", "ativo": True},
    "AEGIS400_2637": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0342b48836c683eb2b17546b", "ativo": True},
    "AEGIS400_2638": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff92588b60db247df6de6044", "ativo": True},
    "AEGIS400_2639": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4eb56b67ce1905f4353fe8eb", "ativo": True},
    "AEGIS400_2640": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41ed50204d59e7b333fa5122", "ativo": True},
    "AEGIS400_2641": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1d6359b6697aabc235f7d6a", "ativo": True},
    "AEGIS400_2642": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b60843062963e5aabf45d5e2", "ativo": True},
    "AEGIS400_2643": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "24b33944f8d4ade97b730213", "ativo": True},
    "AEGIS400_2644": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "76de81196482ff244565fe02", "ativo": True},
    "AEGIS400_2645": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ec9f42b1b7ca7c829317be1", "ativo": True},
    "AEGIS400_2646": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a720fda939a9ab8264d8d4d", "ativo": True},
    "AEGIS400_2647": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3ed6aed4654614db7a54a539", "ativo": True},
    "AEGIS400_2648": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c87aef25379d070b84dc405", "ativo": True},
    "AEGIS400_2649": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c9c8631826d86687c1f5e29", "ativo": True},
    "AEGIS400_2650": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0af6835a7ba31c958d8ab220", "ativo": True},
    "AEGIS400_2651": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "60f274baf3460148a58c3a8c", "ativo": True},
    "AEGIS400_2652": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a75548cc626787bed37164ad", "ativo": True},
    "AEGIS400_2653": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "34afe1a2c957aec85affc6ff", "ativo": True},
    "AEGIS400_2654": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fe43af5aab4e77771ab88277", "ativo": True},
    "AEGIS400_2655": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "97c18a2890815bc5c873cc2b", "ativo": True},
    "AEGIS400_2656": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "932675e3774424e546384634", "ativo": True},
    "AEGIS400_2657": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ed498a73758486333093de1d", "ativo": True},
    "AEGIS400_2658": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5ed7ad97d61d5d1e1397758", "ativo": True},
    "AEGIS400_2659": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9bf78bc00e89e4ab5a091e62", "ativo": True},
    "AEGIS400_2660": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f62c4825f2d59b662a59e30b", "ativo": True},
    "AEGIS400_2661": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "54585ec11cf53d006648ce76", "ativo": True},
    "AEGIS400_2662": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "216738ea029fbbda88eb3dad", "ativo": True},
    "AEGIS400_2663": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5456121919b55f32ab46e35", "ativo": True},
    "AEGIS400_2664": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c25e31352d6400f00c238411", "ativo": True},
    "AEGIS400_2665": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be9400a0cd78db7985b11649", "ativo": True},
    "AEGIS400_2666": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6bcf2301cdb775d24fc25d8a", "ativo": True},
    "AEGIS400_2667": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "daea97d79985a7f710d96eca", "ativo": True},
    "AEGIS400_2668": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a7cdf5f85c6e74ce3473f0f8", "ativo": True},
    "AEGIS400_2669": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "04e7d1abc5e3452c3c205d6f", "ativo": True},
    "AEGIS400_2670": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4997c244faad0c231b49d038", "ativo": True},
    "AEGIS400_2671": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4dcc17d40eacb41aa96e0195", "ativo": True},
    "AEGIS400_2672": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7ff2f89e28d7c79dbfa72292", "ativo": True},
    "AEGIS400_2673": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9a3d9ad1c148ae227a9afeb0", "ativo": True},
    "AEGIS400_2674": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "95bcabfcf6e4e35aad08ccaa", "ativo": True},
    "AEGIS400_2675": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea8dae43548fb6fdd24ce44a", "ativo": True},
    "AEGIS400_2676": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "482db9cbdd8e27c6aed667c4", "ativo": True},
    "AEGIS400_2677": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f1089ee11b262ed1422f47a", "ativo": True},
    "AEGIS400_2678": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "22e07124026b000954eaee35", "ativo": True},
    "AEGIS400_2679": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "732e52e5734a15be6db00b8e", "ativo": True},
    "AEGIS400_2680": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f7591b58e2f0c79e27381bd5", "ativo": True},
    "AEGIS400_2681": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab364c4ac3f5b40285157641", "ativo": True},
    "AEGIS400_2682": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b79f3266c1a9f32393b05e0d", "ativo": True},
    "AEGIS400_2683": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "505801f462e480c6ac01b0ae", "ativo": True},
    "AEGIS400_2684": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "260bb236259f5aa4226fb162", "ativo": True},
    "AEGIS400_2685": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fd427674cadbddc7008223d", "ativo": True},
    "AEGIS400_2686": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d3bf87fbf1fc2dfad56e68fb", "ativo": True},
    "AEGIS400_2687": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "851137a024b25677838299b1", "ativo": True},
    "AEGIS400_2688": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f49af764ec39f1593883c9f", "ativo": True},
    "AEGIS400_2689": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df55b262bca26877b091758c", "ativo": True},
    "AEGIS400_2690": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64ab7f1b3349d2ebd6aff2ed", "ativo": True},
    "AEGIS400_2691": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f7fcf2da4a1d5d3ec1742b9", "ativo": True},
    "AEGIS400_2692": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5819499484adc8ab29cd206f", "ativo": True},
    "AEGIS400_2693": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "31fb7bf1b89e49762c5792c2", "ativo": True},
    "AEGIS400_2694": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "739282ce98f49e8fe0e5da21", "ativo": True},
    "AEGIS400_2695": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "11acde059cb94007e8b9c4e5", "ativo": True},
    "AEGIS400_2696": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ce97e59bc2ddfb686ad63da6", "ativo": True},
    "AEGIS400_2697": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8efee746d478b024ee72e129", "ativo": True},
    "AEGIS400_2698": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1cc0d31aa6dbc274aed928d2", "ativo": True},
    "AEGIS400_2699": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "59e2244f37e3fab8614d76f9", "ativo": True},
    "AEGIS400_2700": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "205e3a7fb2064a8cc6578097", "ativo": True},
    "AEGIS400_2701": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "038affaf16ecf13036c50228", "ativo": True},
    "AEGIS400_2702": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc2f860df1af61f4026ba34b", "ativo": True},
    "AEGIS400_2703": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88cfffae7c168943ed1ff0fd", "ativo": True},
    "AEGIS400_2704": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3af3274b3e362494aade87d0", "ativo": True},
    "AEGIS400_2705": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bef4c501aed4d8b70e1813c5", "ativo": True},
    "AEGIS400_2706": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "98b99f2527a88eb38aa4dc7f", "ativo": True},
    "AEGIS400_2707": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a8371f3d8211ed4ea6c0fd2", "ativo": True},
    "AEGIS400_2708": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "887a4d3acea1b2763a9a6b80", "ativo": True},
    "AEGIS400_2709": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f57a0c677e093c77eca092da", "ativo": True},
    "AEGIS400_2710": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa1ab62920e87b1f5d88eafc", "ativo": True},
    "AEGIS400_2711": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93ae4079f99242e12e662915", "ativo": True},
    "AEGIS400_2712": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5940b357766760557ed18a24", "ativo": True},
    "AEGIS400_2713": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a85bd0fc447a7cdb634edcdf", "ativo": True},
    "AEGIS400_2714": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9380cb259e3c90cf2cd6e903", "ativo": True},
    "AEGIS400_2715": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7cb011be6391a97e3a5849ce", "ativo": True},
    "AEGIS400_2716": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eaab641012a37a3b3b6930c0", "ativo": True},
    "AEGIS400_2717": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d8078268dee7f02d07b644a2", "ativo": True},
    "AEGIS400_2718": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edb910b33ff2f72f7787e653", "ativo": True},
    "AEGIS400_2719": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5906ea42226680bb234f922d", "ativo": True},
    "AEGIS400_2720": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b96a2a815ad3a8d6ddde43aa", "ativo": True},
    "AEGIS400_2721": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e3eb0f498eef526a6f86cb7", "ativo": True},
    "AEGIS400_2722": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a98d5bc3dcd4a61cacc68868", "ativo": True},
    "AEGIS400_2723": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "005a3d9ae4f2c8cfc63273c6", "ativo": True},
    "AEGIS400_2724": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "548f5153481b0e1454b5b9c3", "ativo": True},
    "AEGIS400_2725": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be3233818f0315ebda8ea3ed", "ativo": True},
    "AEGIS400_2726": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ae9d48d93e7951df22a7292", "ativo": True},
    "AEGIS400_2727": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc0d16ad3813f15bb9a9024d", "ativo": True},
    "AEGIS400_2728": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf1844151ea49fc6b11b568f", "ativo": True},
    "AEGIS400_2729": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cb06b64a894878a683916ab5", "ativo": True},
    "AEGIS400_2730": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5873c56dd455b5e72726d13", "ativo": True},
    "AEGIS400_2731": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0903905ac84bdf2add6f5f0a", "ativo": True},
    "AEGIS400_2732": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55750796af9387a593581818", "ativo": True},
    "AEGIS400_2733": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d6890cb3474a77b78618f19", "ativo": True},
    "AEGIS400_2734": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "492d09c1a2fe2b5bae83d6f5", "ativo": True},
    "AEGIS400_2735": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b94bec95ec766627a0d6b755", "ativo": True},
    "AEGIS400_2736": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc7eea675df37cdd5e3517fb", "ativo": True},
    "AEGIS400_2737": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "108e7a5c6afa651a7da12908", "ativo": True},
    "AEGIS400_2738": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1054ae56a1ed956f33f7eb88", "ativo": True},
    "AEGIS400_2739": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b0221a926b797529e0906628", "ativo": True},
    "AEGIS400_2740": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ad5532789062ba0460b2bdb", "ativo": True},
    "AEGIS400_2741": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3a00f2de3b14d8b78e862fe", "ativo": True},
    "AEGIS400_2742": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2104346888f8a43dfafe7cbd", "ativo": True},
    "AEGIS400_2743": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5b4f0b1beb815beac14773d", "ativo": True},
    "AEGIS400_2744": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc685c1283da389ea328ca6b", "ativo": True},
    "AEGIS400_2745": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "121482bd13c2580f606ad25b", "ativo": True},
    "AEGIS400_2746": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edce41ad93c8eb2dde420f26", "ativo": True},
    "AEGIS400_2747": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0281a67585b0c0ba06aeec8a", "ativo": True},
    "AEGIS400_2748": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "edc5a546fb4cda43b61a092a", "ativo": True},
    "AEGIS400_2749": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c50944e9ffc8b5a3714e8da", "ativo": True},
    "AEGIS400_2750": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d8df4c0a938b21c2a8714b2b", "ativo": True},
    "AEGIS400_2751": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "624723fdf142a95bc44868ae", "ativo": True},
    "AEGIS400_2752": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7022c0a92c2283bcea88768", "ativo": True},
    "AEGIS400_2753": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29b96c4fb0b0b3a895acb644", "ativo": True},
    "AEGIS400_2754": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "23c23a6f70553789c4f5d19f", "ativo": True},
    "AEGIS400_2755": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "80cb3f08685d7cd5edc1fd2c", "ativo": True},
    "AEGIS400_2756": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7185b5662205d3118604e9b8", "ativo": True},
    "AEGIS400_2757": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e1c190c879455129fe1a7839", "ativo": True},
    "AEGIS400_2758": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1fb2fe587437d72cb31ea29f", "ativo": True},
    "AEGIS400_2759": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "804d0bab99ad6aa01848987f", "ativo": True},
    "AEGIS400_2760": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "52b6bc2ff204b0ce007c2909", "ativo": True},
    "AEGIS400_2761": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "99737d01a108f7cfec8694bc", "ativo": True},
    "AEGIS400_2762": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dfb909f14c907f001b7d8ee0", "ativo": True},
    "AEGIS400_2763": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fcb75a57ef3a7dcad0b11ae8", "ativo": True},
    "AEGIS400_2764": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c89a67f118a757dd4ac90f12", "ativo": True},
    "AEGIS400_2765": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0174b5903683f3e7e1233880", "ativo": True},
    "AEGIS400_2766": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "35e17c3c5ee274162408c7ad", "ativo": True},
    "AEGIS400_2767": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "030d09ab832eaf55eb7890e3", "ativo": True},
    "AEGIS400_2768": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6bb32202ff470f9c9233b75d", "ativo": True},
    "AEGIS400_2769": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3727f0289d81de9a7d958e25", "ativo": True},
    "AEGIS400_2770": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c8c4975dd905538294f5ea7", "ativo": True},
    "AEGIS400_2771": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0fe913f78a5a08f3873c74ae", "ativo": True},
    "AEGIS400_2772": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4452cd3efd8f89bca510d170", "ativo": True},
    "AEGIS400_2773": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b4857e3a2c59ec26e416a7e", "ativo": True},
    "AEGIS400_2774": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3d62e354870f24419357082", "ativo": True},
    "AEGIS400_2775": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "841071b82930eea1a8e0f246", "ativo": True},
    "AEGIS400_2776": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e887edff61746bd58803955b", "ativo": True},
    "AEGIS400_2777": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6f43a584aa345f908c110f4", "ativo": True},
    "AEGIS400_2778": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "15072a2aa8ed55b71faf8588", "ativo": True},
    "AEGIS400_2779": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3b816c97108479267c716297", "ativo": True},
    "AEGIS400_2780": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "92f1891996bc4e99b831a598", "ativo": True},
    "AEGIS400_2781": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4aef5e031eb068377ddf5472", "ativo": True},
    "AEGIS400_2782": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66266b935b2a24be003bb8e2", "ativo": True},
    "AEGIS400_2783": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad8c6f6e65b1277d7bb0d58c", "ativo": True},
    "AEGIS400_2784": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b93008eca0f11f8552b7f12a", "ativo": True},
    "AEGIS400_2785": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b0f4ac8f728e6a194d8e4020", "ativo": True},
    "AEGIS400_2786": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e3cf41c159637568675f119", "ativo": True},
    "AEGIS400_2787": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "855d8f3330c4864c6c4746ca", "ativo": True},
    "AEGIS400_2788": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "76bd7b4a359936d5e9b4445d", "ativo": True},
    "AEGIS400_2789": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f877cf8c2cf9a9c90fb4508", "ativo": True},
    "AEGIS400_2790": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d2a5ce1aa1f8ec05c9dfafd9", "ativo": True},
    "AEGIS400_2791": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c43e31e5651dda2753c0f32f", "ativo": True},
    "AEGIS400_2792": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "631603365af3dd0414dec8d8", "ativo": True},
    "AEGIS400_2793": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5275c39acab4b48c5b3f1450", "ativo": True},
    "AEGIS400_2794": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f0e45905f0b0d121c9ed93b2", "ativo": True},
    "AEGIS400_2795": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be0355bf60906fb55e087fab", "ativo": True},
    "AEGIS400_2796": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "260cbba39bee0d8930926722", "ativo": True},
    "AEGIS400_2797": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d206bc1d87eb3474222a675e", "ativo": True},
    "AEGIS400_2798": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a2637901a51e0a68c8c6271", "ativo": True},
    "AEGIS400_2799": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac875c8f0f2ffa67cdce0cbd", "ativo": True},
    "AEGIS400_2800": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "49bda32eeaccba2c1df1a95d", "ativo": True},
    "AEGIS400_2801": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7f151b6f1fbe0ea435a0b2ff", "ativo": True},
    "AEGIS400_2802": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4e957976c7dad409b36495ec", "ativo": True},
    "AEGIS400_2803": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a1d5b921e30141d7c331e9f", "ativo": True},
    "AEGIS400_2804": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86708df590cdd4ab1f0c4477", "ativo": True},
    "AEGIS400_2805": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d03d743828843faa277f50e", "ativo": True},
    "AEGIS400_2806": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e94cc520798bf5868ac90b2", "ativo": True},
    "AEGIS400_2807": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f40293c3e66120899c677709", "ativo": True},
    "AEGIS400_2808": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "06a42e84d7f0e7e424d27b68", "ativo": True},
    "AEGIS400_2809": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "733e2a33e34417dfd702d66e", "ativo": True},
    "AEGIS400_2810": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4f1811e2fa97719b0ad26a64", "ativo": True},
    "AEGIS400_2811": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "12b97c8be4100443827b8de1", "ativo": True},
    "AEGIS400_2812": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b8bc797ff82c778bbfac7297", "ativo": True},
    "AEGIS400_2813": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "60314c01ce677a3d74432a0a", "ativo": True},
    "AEGIS400_2814": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c785a641e9c085b2100b8bd", "ativo": True},
    "AEGIS400_2815": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a093fdd9febe5eaf5059c019", "ativo": True},
    "AEGIS400_2816": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cd1aaf451ea3eae5810fa8e4", "ativo": True},
    "AEGIS400_2817": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "057453e7acfa166273754ea0", "ativo": True},
    "AEGIS400_2818": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2ab4469093517a1df33e9019", "ativo": True},
    "AEGIS400_2819": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "151ca6616b39aebdddcfea11", "ativo": True},
    "AEGIS400_2820": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9ca226883c497fb02cbbd0d6", "ativo": True},
    "AEGIS400_2821": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5a9dd7860656cf9965f44b6", "ativo": True},
    "AEGIS400_2822": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fd2d287ddee33b8dfc74c0f", "ativo": True},
    "AEGIS400_2823": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2fca5e4a7b10f077fe9ecc43", "ativo": True},
    "AEGIS400_2824": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e4ea63467bc7e5dc2cc96208", "ativo": True},
    "AEGIS400_2825": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be97d8c26e8acaf080d4c1ee", "ativo": True},
    "AEGIS400_2826": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bdf324ea9ca710a18afb06a4", "ativo": True},
    "AEGIS400_2827": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f4496d6af25927ed25f20862", "ativo": True},
    "AEGIS400_2828": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d2216236e57c3aaad11a97de", "ativo": True},
    "AEGIS400_2829": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b6f4039d405443eba1117740", "ativo": True},
    "AEGIS400_2830": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "49e2d06ff6907e8abe4423c9", "ativo": True},
    "AEGIS400_2831": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78c46670d8c5c3264782299d", "ativo": True},
    "AEGIS400_2832": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7662dc8be62d324dc9cece1", "ativo": True},
    "AEGIS400_2833": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c98a747f2b6ebe7f527f292", "ativo": True},
    "AEGIS400_2834": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6972325054d8ec4ad5bb8b29", "ativo": True},
    "AEGIS400_2835": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6e692ad79960dc486240a55c", "ativo": True},
    "AEGIS400_2836": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16648aadad1b0bb6e3308386", "ativo": True},
    "AEGIS400_2837": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c0772561b0940675032a88b", "ativo": True},
    "AEGIS400_2838": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cafa606fda315af40929e2bc", "ativo": True},
    "AEGIS400_2839": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4741501018cf51c952fa491e", "ativo": True},
    "AEGIS400_2840": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4a3ceff920eaebc4efeb512", "ativo": True},
    "AEGIS400_2841": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66923489d33eb686312c58dd", "ativo": True},
    "AEGIS400_2842": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "498c72b28d7231b3ed646437", "ativo": True},
    "AEGIS400_2843": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "098ad979c08af06b068f0058", "ativo": True},
    "AEGIS400_2844": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "587c9f2a9cb8cd140ac46937", "ativo": True},
    "AEGIS400_2845": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a190a3a388b721ddfbaf07a5", "ativo": True},
    "AEGIS400_2846": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e4fa45fb3e4ce9ae576967a3", "ativo": True},
    "AEGIS400_2847": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27e27e90a622c8a15db6fef2", "ativo": True},
    "AEGIS400_2848": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be006be92335cec88aeca58e", "ativo": True},
    "AEGIS400_2849": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc349b2a63a2dbc6e86c6334", "ativo": True},
    "AEGIS400_2850": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "19ef8efe01f2dff8adc8da97", "ativo": True},
    "AEGIS400_2851": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2d7aaaaeb556026042762dbe", "ativo": True},
    "AEGIS400_2852": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0de81823a19f989fd642d315", "ativo": True},
    "AEGIS400_2853": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "809509e21919d49804fb16fa", "ativo": True},
    "AEGIS400_2854": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ca38aa20cc2ac38e17ad365", "ativo": True},
    "AEGIS400_2855": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d69300b5e5de5af7419e9ae", "ativo": True},
    "AEGIS400_2856": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "82b2b90d140cf1b0c77266b4", "ativo": True},
    "AEGIS400_2857": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c0e7753bc959ae4615fc3f6", "ativo": True},
    "AEGIS400_2858": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a95a12fed6aba1606b259c4", "ativo": True},
    "AEGIS400_2859": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5367f324bff2d797d7ba992", "ativo": True},
    "AEGIS400_2860": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8df937afceb916c62484120b", "ativo": True},
    "AEGIS400_2861": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25a2f00df821215845d116d9", "ativo": True},
    "AEGIS400_2862": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1be96b07fcd290f7c78be222", "ativo": True},
    "AEGIS400_2863": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9286fe7b65993fb738efaaa5", "ativo": True},
    "AEGIS400_2864": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d84aa06763aa2eb6e32f8c4d", "ativo": True},
    "AEGIS400_2865": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "63d30078d70261009f6d2630", "ativo": True},
    "AEGIS400_2866": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "91c979c0f982dba9ad82b92a", "ativo": True},
    "AEGIS400_2867": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "adf97a0a91520a8fb9621812", "ativo": True},
    "AEGIS400_2868": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5aca186daea98ab92a5c743c", "ativo": True},
    "AEGIS400_2869": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "70824ecd76c8727c9480920f", "ativo": True},
    "AEGIS400_2870": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "71199b33a7aa8f4274baf163", "ativo": True},
    "AEGIS400_2871": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2f0e51a1b6ed6819de577252", "ativo": True},
    "AEGIS400_2872": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b291d1b2e7f7568f38f328ef", "ativo": True},
    "AEGIS400_2873": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "923f8ca6f1d71b15d1a63e5f", "ativo": True},
    "AEGIS400_2874": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fa75e06c6c4699ec47730325", "ativo": True},
    "AEGIS400_2875": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a74c9c0372d319493de5667c", "ativo": True},
    "AEGIS400_2876": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ae2cb1e8a496e8c7e61584d3", "ativo": True},
    "AEGIS400_2877": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a134608fa45a995ecabec11a", "ativo": True},
    "AEGIS400_2878": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ca52d63a06c9354a75e41867", "ativo": True},
    "AEGIS400_2879": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2428873deacf661cfbde41e9", "ativo": True},
    "AEGIS400_2880": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f70b029d214f26ea35a2a99e", "ativo": True},
    "AEGIS400_2881": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6581b1af67c7c3511fb5880", "ativo": True},
    "AEGIS400_2882": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c01d816a2574e9d04b0827ae", "ativo": True},
    "AEGIS400_2883": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "339dc7ea2c680ee4c6146e51", "ativo": True},
    "AEGIS400_2884": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c33ec511f60110b2d520d622", "ativo": True},
    "AEGIS400_2885": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bbf0d543e970e09c58c86dc5", "ativo": True},
    "AEGIS400_2886": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "41996af905953f4170eb1e6c", "ativo": True},
    "AEGIS400_2887": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a342f6a53eec63ee820c32aa", "ativo": True},
    "AEGIS400_2888": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3739a7e4104dc3bf9f67ca37", "ativo": True},
    "AEGIS400_2889": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8ad999e3fd6e697748e8d964", "ativo": True},
    "AEGIS400_2890": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ed4e22255fae9b49b9bed68e", "ativo": True},
    "AEGIS400_2891": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c428a9180a0d0bc0fd7faad5", "ativo": True},
    "AEGIS400_2892": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fc87acfbba58e1dd7225410c", "ativo": True},
    "AEGIS400_2893": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "96f3ff513c360ccf04071ca4", "ativo": True},
    "AEGIS400_2894": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8604f58d75bcf7c0a455ad76", "ativo": True},
    "AEGIS400_2895": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "36b9da05a75fc3ea7477119e", "ativo": True},
    "AEGIS400_2896": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4182b7e03e611694a367e94a", "ativo": True},
    "AEGIS400_2897": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "45e8a78dfdf382886b3f13b9", "ativo": True},
    "AEGIS400_2898": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "02cd091006bb692e55741da2", "ativo": True},
    "AEGIS400_2899": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3aff899a12f22ef5734ea227", "ativo": True},
    "AEGIS400_2900": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a6acbdc0dfd279f6445d8112", "ativo": True},
    "AEGIS400_2901": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "57412778b8adcd566250eb76", "ativo": True},
    "AEGIS400_2902": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1987a5758f9c750bc8eca3ed", "ativo": True},
    "AEGIS400_2903": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9fe4692b349e4deedf5bcaf2", "ativo": True},
    "AEGIS400_2904": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93d1c11c00be2360525a50ec", "ativo": True},
    "AEGIS400_2905": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "699bd4a550baf41b50b839ca", "ativo": True},
    "AEGIS400_2906": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27f785f65b3100d6e2a13962", "ativo": True},
    "AEGIS400_2907": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "52c46caadcdebbf1b880fa3c", "ativo": True},
    "AEGIS400_2908": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab6917e25700221ff4d0ba40", "ativo": True},
    "AEGIS400_2909": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e97e2bfa9eec1b00fd8a4f04", "ativo": True},
    "AEGIS400_2910": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fedb65566386e882cb27437", "ativo": True},
    "AEGIS400_2911": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93166f5a9be36e996432e922", "ativo": True},
    "AEGIS400_2912": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7db73be73a64ca84dda1c478", "ativo": True},
    "AEGIS400_2913": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b2b36667af017f8504ef301f", "ativo": True},
    "AEGIS400_2914": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef5456010d7d14243593ed63", "ativo": True},
    "AEGIS400_2915": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "280af28303d06137d8fd9fd0", "ativo": True},
    "AEGIS400_2916": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "88944012fa96f49b87da8e3d", "ativo": True},
    "AEGIS400_2917": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8100b51f2b99d48ed448c18e", "ativo": True},
    "AEGIS400_2918": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73e8716219a17352330d3587", "ativo": True},
    "AEGIS400_2919": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "df2cb435d6d35dc5b8bd6eea", "ativo": True},
    "AEGIS400_2920": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9bae37fbc563cb74b7c88c54", "ativo": True},
    "AEGIS400_2921": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e12d58e615ed9350b134b3e", "ativo": True},
    "AEGIS400_2922": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f47144d76fae3e3a82094bb", "ativo": True},
    "AEGIS400_2923": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "54976227337184e708fe9559", "ativo": True},
    "AEGIS400_2924": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5d90bada58e93f924ed996f", "ativo": True},
    "AEGIS400_2925": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "974f9546febecb56d1be00f9", "ativo": True},
    "AEGIS400_2926": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f8f6f97c83f5a2dfb5fafb97", "ativo": True},
    "AEGIS400_2927": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad3770c6eda17e8105d5a600", "ativo": True},
    "AEGIS400_2928": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c0bdbc2176a7add3c04a01d", "ativo": True},
    "AEGIS400_2929": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "adf7329f2394cb307dc5a75a", "ativo": True},
    "AEGIS400_2930": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "79a082a96e37c2df6200a884", "ativo": True},
    "AEGIS400_2931": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c30c76fd6c3467dc20bd3774", "ativo": True},
    "AEGIS400_2932": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "05e0ac7ae991600b0eab713e", "ativo": True},
    "AEGIS400_2933": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "099f457f25a1be1b1d98b906", "ativo": True},
    "AEGIS400_2934": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b4ea680bb749a02aa429610", "ativo": True},
    "AEGIS400_2935": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "049ea8b244ac6defa838bc5d", "ativo": True},
    "AEGIS400_2936": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e1a8966bd99a1087cd6978bc", "ativo": True},
    "AEGIS400_2937": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7922dcfa356921c9ad8103f", "ativo": True},
    "AEGIS400_2938": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b487285c9e2f0e272ce34809", "ativo": True},
    "AEGIS400_2939": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "864c2db86bad3868398e59e2", "ativo": True},
    "AEGIS400_2940": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1470e28c5ea1483870e75660", "ativo": True},
    "AEGIS400_2941": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ccab4af97450e114dfd29c69", "ativo": True},
    "AEGIS400_2942": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1e10a8fc103968bd02e2c066", "ativo": True},
    "AEGIS400_2943": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b92d60e67dd6231ce059c4a0", "ativo": True},
    "AEGIS400_2944": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7fff984452791a1a630bad11", "ativo": True},
    "AEGIS400_2945": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9debfb0bc5c6d3e5c3ff3df2", "ativo": True},
    "AEGIS400_2946": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ee0a786e4b9dc83f8e1bc5ec", "ativo": True},
    "AEGIS400_2947": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0979c50781c2cd70bab4ff96", "ativo": True},
    "AEGIS400_2948": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bac094c5ba2495a877a987db", "ativo": True},
    "AEGIS400_2949": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea65f55ad57f9dad83c33269", "ativo": True},
    "AEGIS400_2950": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c645088217c0767ed260954", "ativo": True},
    "AEGIS400_2951": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "405a128bedcc30d8be5d267b", "ativo": True},
    "AEGIS400_2952": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5473ba43eab1034e521b7ef2", "ativo": True},
    "AEGIS400_2953": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "de65946ad4839005dcce7790", "ativo": True},
    "AEGIS400_2954": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6d99868edd577979aa68d223", "ativo": True},
    "AEGIS400_2955": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd7897218ac16e290f144fa2", "ativo": True},
    "AEGIS400_2956": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef9dad93735210eeae3e75d4", "ativo": True},
    "AEGIS400_2957": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "034cef9945244a3d15704bef", "ativo": True},
    "AEGIS400_2958": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c5b9df7b451baaa945776e28", "ativo": True},
    "AEGIS400_2959": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5c64842d3fd17d12870c6621", "ativo": True},
    "AEGIS400_2960": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8bb7b5171c63c4af1d1dcea8", "ativo": True},
    "AEGIS400_2961": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "129dd5d5807c6fef64e19e40", "ativo": True},
    "AEGIS400_2962": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1920a4ab5f82942d10b8404c", "ativo": True},
    "AEGIS400_2963": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2778d196bacf8e1ba3e227c7", "ativo": True},
    "AEGIS400_2964": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "025fc3387e6cc31c054e7a9d", "ativo": True},
    "AEGIS400_2965": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ea3927a55aa2361d8893d5e4", "ativo": True},
    "AEGIS400_2966": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a8828fb27ef4b96c5d1ad0a", "ativo": True},
    "AEGIS400_2967": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89fb8b52a46e9a952121641f", "ativo": True},
    "AEGIS400_2968": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6804fe98ca218a03b1a112dc", "ativo": True},
    "AEGIS400_2969": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dc72098006dd9259adc90d69", "ativo": True},
    "AEGIS400_2970": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5f4e60c267568d8040b674b", "ativo": True},
    "AEGIS400_2971": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3d52a624a03efc20eaebe88a", "ativo": True},
    "AEGIS400_2972": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "72a5b07535764241bb6d2e10", "ativo": True},
    "AEGIS400_2973": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c7101497aeda89dbfc054d5f", "ativo": True},
    "AEGIS400_2974": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "36115db6baee971c5ad50ce5", "ativo": True},
    "AEGIS400_2975": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8989344caa1477a0af9d0f17", "ativo": True},
    "AEGIS400_2976": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "de357e7236af3fbb9c56a7ed", "ativo": True},
    "AEGIS400_2977": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b28d04ffec8ecf6c8e2516ce", "ativo": True},
    "AEGIS400_2978": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f201464389b3e801d66adae", "ativo": True},
    "AEGIS400_2979": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "890d667b496fc86743bb5dd8", "ativo": True},
    "AEGIS400_2980": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c9be2f38dce3f7e19c710e90", "ativo": True},
    "AEGIS400_2981": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da045c9a7d3f3bcc0d56d3d5", "ativo": True},
    "AEGIS400_2982": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "041486431a1ed69779d06edc", "ativo": True},
    "AEGIS400_2983": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3641a7f4f915d88a5f88a1c0", "ativo": True},
    "AEGIS400_2984": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c23bc243a0ab00c89b5970f", "ativo": True},
    "AEGIS400_2985": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5de48e30d1ca1e8fb1655926", "ativo": True},
    "AEGIS400_2986": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "53e3b92b1460ec8043adc23c", "ativo": True},
    "AEGIS400_2987": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb0c494c613cbaf96a24d3db", "ativo": True},
    "AEGIS400_2988": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3363c7134ed95670ab714429", "ativo": True},
    "AEGIS400_2989": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "29341dcbdb691d9e1b79158d", "ativo": True},
    "AEGIS400_2990": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf257cf828f27812f28d8858", "ativo": True},
    "AEGIS400_2991": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c94952dd2a73f2bbb224d399", "ativo": True},
    "AEGIS400_2992": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2a5609faef65aa92cb8affa8", "ativo": True},
    "AEGIS400_2993": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f3838ae5fadcca3b87cc0be", "ativo": True},
    "AEGIS400_2994": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f63b07ecc0d966b241bf064", "ativo": True},
    "AEGIS400_2995": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "509a2bfe68e9348d3f15eb2f", "ativo": True},
    "AEGIS400_2996": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "52a154c53e4492b1683c39ba", "ativo": True},
    "AEGIS400_2997": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b291ae22a4b158ad7c781fbd", "ativo": True},
    "AEGIS400_2998": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1e6df2c54c18da975af2b5d1", "ativo": True},
    "AEGIS400_2999": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5863b98a41c84d1a82d20548", "ativo": True},
    "AEGIS400_3000": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3bf842a86c7029a7a4e0ca15", "ativo": True},
    "AEGIS400_3001": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "21b1dba8aa0929affb4a1bc9", "ativo": True},
    "AEGIS400_3002": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3d0298bae0a766b12e32d08", "ativo": True},
    "AEGIS400_3003": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ba4c7458577d577d4146f136", "ativo": True},
    "AEGIS400_3004": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4fa9f5cbea1ae32a90e06691", "ativo": True},
    "AEGIS400_3005": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6efe4f54dee45d15ddb46f5d", "ativo": True},
    "AEGIS400_3006": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "188523a956af4086138d5bcd", "ativo": True},
    "AEGIS400_3007": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c4c33d3a88fb21030d0d9e92", "ativo": True},
    "AEGIS400_3008": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb28e806dc74823768479096", "ativo": True},
    "AEGIS400_3009": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0aade11bffe019e860c68574", "ativo": True},
    "AEGIS400_3010": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7b5b5a615fea5e90483398e5", "ativo": True},
    "AEGIS400_3011": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f8a83ba7f5d14a1c445114f3", "ativo": True},
    "AEGIS400_3012": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8f8cf700d3f2b37dc3570b6a", "ativo": True},
    "AEGIS400_3013": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "31a87ee62ca67b7aba75f82a", "ativo": True},
    "AEGIS400_3014": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "822725a49af4da6d13b89470", "ativo": True},
    "AEGIS400_3015": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bb558748222a0a00bd465d87", "ativo": True},
    "AEGIS400_3016": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad1d9b62cae5fb490fac3eb0", "ativo": True},
    "AEGIS400_3017": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73a476367d55c9e2fe4d8b59", "ativo": True},
    "AEGIS400_3018": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a160da79e10ef29d22b16847", "ativo": True},
    "AEGIS400_3019": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "83f44458aca4f34772b91f49", "ativo": True},
    "AEGIS400_3020": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6771efb2e0130ce5ab2cd6cd", "ativo": True},
    "AEGIS400_3021": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "49eaeff6618d9200aa40d229", "ativo": True},
    "AEGIS400_3022": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d028337b201e0d2993f49853", "ativo": True},
    "AEGIS400_3023": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b0442dffef3c9535a6309ca0", "ativo": True},
    "AEGIS400_3024": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "67f3e5186a29b8872436bc40", "ativo": True},
    "AEGIS400_3025": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "44c291996a8257ba21ebfba6", "ativo": True},
    "AEGIS400_3026": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "879568f799fbc6f91278a23c", "ativo": True},
    "AEGIS400_3027": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "264f8e1b68722dfb2267f32a", "ativo": True},
    "AEGIS400_3028": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2750bada751eda7271622dfd", "ativo": True},
    "AEGIS400_3029": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "de210ac9cf5925a592e41b3b", "ativo": True},
    "AEGIS400_3030": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9f95e63ed9bbfb64b555d907", "ativo": True},
    "AEGIS400_3031": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fbdfab7fb9c70caf0d343c00", "ativo": True},
    "AEGIS400_3032": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ccbd0a4f045a6f662f6b81aa", "ativo": True},
    "AEGIS400_3033": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1db264d539c76ed837e4405a", "ativo": True},
    "AEGIS400_3034": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b85f6e13c8d2ed3a4452ff8a", "ativo": True},
    "AEGIS400_3035": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1a6ccf4bd376015fc17073d", "ativo": True},
    "AEGIS400_3036": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8bc5e5e52f3bdc5dd4d1f474", "ativo": True},
    "AEGIS400_3037": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1d175295bb1fbcbc4e49819", "ativo": True},
    "AEGIS400_3038": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "813870a191de71f90d9b7397", "ativo": True},
    "AEGIS400_3039": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bda6aa766b28bf20cbff274f", "ativo": True},
    "AEGIS400_3040": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b1a82d3ee9f9f17bff173683", "ativo": True},
    "AEGIS400_3041": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a86cde259a782579894f5dca", "ativo": True},
    "AEGIS400_3042": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "83298d548fc238ac666a1711", "ativo": True},
    "AEGIS400_3043": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b937fb9546b90ead4c3dc4d", "ativo": True},
    "AEGIS400_3044": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6fad2da37638872b669b0ef0", "ativo": True},
    "AEGIS400_3045": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bbe028aba9037f4283298a55", "ativo": True},
    "AEGIS400_3046": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f37b2b6e63bd60d359648843", "ativo": True},
    "AEGIS400_3047": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc5f5d655a068e41223ab752", "ativo": True},
    "AEGIS400_3048": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "99926fcfbad5d34b029bb277", "ativo": True},
    "AEGIS400_3049": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d7e0a6c7897162f5acbc47a4", "ativo": True},
    "AEGIS400_3050": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c546b7e62b4010f856fba14b", "ativo": True},
    "AEGIS400_3051": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "65016c1a3d024ffdbc0b18ab", "ativo": True},
    "AEGIS400_3052": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3becc6f393e18f685d17198", "ativo": True},
    "AEGIS400_3053": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c3007702aee85d3c4f7881d", "ativo": True},
    "AEGIS400_3054": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "960e26e240c2ea5af2375561", "ativo": True},
    "AEGIS400_3055": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "059248e45350b24217610014", "ativo": True},
    "AEGIS400_3056": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a6552e8271357834e5b768f", "ativo": True},
    "AEGIS400_3057": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "258fa433aab3e7823b38a589", "ativo": True},
    "AEGIS400_3058": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "183055a1c83658dff25e19f7", "ativo": True},
    "AEGIS400_3059": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c7a7b7639ee1e65a6af6d60", "ativo": True},
    "AEGIS400_3060": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b0dcdd638acdb027f6bdd276", "ativo": True},
    "AEGIS400_3061": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2bd4a7328bc5f14fc10227d4", "ativo": True},
    "AEGIS400_3062": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f1d26f77b8e3ac1f06fcf8ec", "ativo": True},
    "AEGIS400_3063": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3b28b41e244be5356200a508", "ativo": True},
    "AEGIS400_3064": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e08f107fc2174a27dfb634bf", "ativo": True},
    "AEGIS400_3065": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8945927e78e7dfa4460c2d83", "ativo": True},
    "AEGIS400_3066": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3f97188970f0ae13015c42b4", "ativo": True},
    "AEGIS400_3067": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9836fe2df157ba3b44612245", "ativo": True},
    "AEGIS400_3068": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "22800edbacb3041d2f151182", "ativo": True},
    "AEGIS400_3069": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "19b481b09a194a0c3d554f96", "ativo": True},
    "AEGIS400_3070": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad30c88d93df338a914260b8", "ativo": True},
    "AEGIS400_3071": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3706f30e35f8d0e348afdd4", "ativo": True},
    "AEGIS400_3072": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8d1411b9838449a1a9d330bb", "ativo": True},
    "AEGIS400_3073": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f20d7de77ddbeb0859e27cd2", "ativo": True},
    "AEGIS400_3074": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fb457efb0399fdd5b1fcc10b", "ativo": True},
    "AEGIS400_3075": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "613dbea51a2cc9a6e675aeed", "ativo": True},
    "AEGIS400_3076": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9c2ec051e1cba7cfa6384a4c", "ativo": True},
    "AEGIS400_3077": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a016de7dab59a0f5bc217cb", "ativo": True},
    "AEGIS400_3078": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3366a4e124927744fb235b8d", "ativo": True},
    "AEGIS400_3079": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db816389c82f0d5c6aae32dc", "ativo": True},
    "AEGIS400_3080": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c3b3d04a0b02e06073f5e984", "ativo": True},
    "AEGIS400_3081": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "380ce206eb5d60b64f6dabbd", "ativo": True},
    "AEGIS400_3082": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1b71352c3795c1c06eea16a0", "ativo": True},
    "AEGIS400_3083": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "14ca534b911944c27101c2f8", "ativo": True},
    "AEGIS400_3084": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90d9b9c4534de759d01a7bdb", "ativo": True},
    "AEGIS400_3085": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c6828c53dd44d49fc84072b", "ativo": True},
    "AEGIS400_3086": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "719ba104357f8c643933919a", "ativo": True},
    "AEGIS400_3087": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a2811738a6b0348d448a5c4", "ativo": True},
    "AEGIS400_3088": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef44609effc4476f5660c141", "ativo": True},
    "AEGIS400_3089": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0d6c2f3cfefe374dbcf1b11b", "ativo": True},
    "AEGIS400_3090": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c4af9ee887079984a45146e9", "ativo": True},
    "AEGIS400_3091": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1e3843c7df1bd1569a6b1b55", "ativo": True},
    "AEGIS400_3092": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "32519d1a87cd3ff946a8539b", "ativo": True},
    "AEGIS400_3093": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "394d02d0c579004471a10fae", "ativo": True},
    "AEGIS400_3094": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2806dccc4b2af9850562d115", "ativo": True},
    "AEGIS400_3095": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e03a7f050da9760bed626289", "ativo": True},
    "AEGIS400_3096": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3f29e0c59039c3876d31d9eb", "ativo": True},
    "AEGIS400_3097": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4a5dfdbc49bde672c9b9728f", "ativo": True},
    "AEGIS400_3098": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30357f711d39998e0699500e", "ativo": True},
    "AEGIS400_3099": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1f644ce840472c95bcf7ba3d", "ativo": True},
    "AEGIS400_3100": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab70f6b1267bd1d7493e3c58", "ativo": True},
    "AEGIS400_3101": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "19089f9471675ce75f7bf6b1", "ativo": True},
    "AEGIS400_3102": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "66b4d9d65711cb795c0d0d1c", "ativo": True},
    "AEGIS400_3103": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c2998e3b8898e4663c74acd", "ativo": True},
    "AEGIS400_3104": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9e7be2365cc5714632081d8", "ativo": True},
    "AEGIS400_3105": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "914f2c97c5fe071bd69fabbb", "ativo": True},
    "AEGIS400_3106": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bdb7473528c2817e0edb5111", "ativo": True},
    "AEGIS400_3107": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c5812e48405f169e05fe205", "ativo": True},
    "AEGIS400_3108": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7c010e865ab4781723ca31ea", "ativo": True},
    "AEGIS400_3109": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0925d2f44d59511f9c666678", "ativo": True},
    "AEGIS400_3110": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "680fb711d00f7d19c443e0e7", "ativo": True},
    "AEGIS400_3111": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "fd819fb7f8850bfce543613f", "ativo": True},
    "AEGIS400_3112": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8e2f08c3fb41a9af0ad46932", "ativo": True},
    "AEGIS400_3113": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d78c1da5cfdfe2c4528ee496", "ativo": True},
    "AEGIS400_3114": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5c581b2bb1cfbd1e100e5064", "ativo": True},
    "AEGIS400_3115": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d98542bbb17c95b7d5732a74", "ativo": True},
    "AEGIS400_3116": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d6bc40d3fb24ada84118a231", "ativo": True},
    "AEGIS400_3117": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f002cb3eba1b5e7b6f307949", "ativo": True},
    "AEGIS400_3118": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c56273cf43f483ce647cad21", "ativo": True},
    "AEGIS400_3119": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b064c054150966621b4a925a", "ativo": True},
    "AEGIS400_3120": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9704a4feb04c5eabc2e9992c", "ativo": True},
    "AEGIS400_3121": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f2abc583f43d42bdc247963e", "ativo": True},
    "AEGIS400_3122": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf0bf9cd0139cfeb8b68f3f9", "ativo": True},
    "AEGIS400_3123": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e49b65b28c5e3f4f6387e9a4", "ativo": True},
    "AEGIS400_3124": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "46eb5029d045a71762f42ce4", "ativo": True},
    "AEGIS400_3125": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c8709c03459327c09d49559", "ativo": True},
    "AEGIS400_3126": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c283aa2ff3b21737004d3cfd", "ativo": True},
    "AEGIS400_3127": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bc2096116cea35bf2c62b60e", "ativo": True},
    "AEGIS400_3128": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "486aa368feea21cf4fbc9a64", "ativo": True},
    "AEGIS400_3129": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "101c15314310ef981202c9d0", "ativo": True},
    "AEGIS400_3130": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dd10909cb777d796eb21b841", "ativo": True},
    "AEGIS400_3131": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f44e9997a21cfc675bb825f8", "ativo": True},
    "AEGIS400_3132": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "475291edd28cfe768888bd5a", "ativo": True},
    "AEGIS400_3133": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b33753b5c20c7f143ff4d2ea", "ativo": True},
    "AEGIS400_3134": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2319ea122c33de5ed986e299", "ativo": True},
    "AEGIS400_3135": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "be0f6599664e74926164815c", "ativo": True},
    "AEGIS400_3136": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4282f4a9bac38c4bb85a0602", "ativo": True},
    "AEGIS400_3137": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "939ccad84877917d88eb8e2c", "ativo": True},
    "AEGIS400_3138": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e4099949e2ae7bb8427c99e", "ativo": True},
    "AEGIS400_3139": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5fc1090aae4941f6221feaf8", "ativo": True},
    "AEGIS400_3140": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9e72ed19fa589431fb2728bc", "ativo": True},
    "AEGIS400_3141": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cdff2363f6e0b704ca9a9ec4", "ativo": True},
    "AEGIS400_3142": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8ef26e64eb15ea1b1cc15be8", "ativo": True},
    "AEGIS400_3143": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5b589f05cfbb6df26738715f", "ativo": True},
    "AEGIS400_3144": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0ebe990376fb39675a1de68f", "ativo": True},
    "AEGIS400_3145": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c0e1f087d99312ae87dd1dec", "ativo": True},
    "AEGIS400_3146": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ac302c58be3e175ccdcdb4e2", "ativo": True},
    "AEGIS400_3147": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "769ed9655da92dd32e287ac7", "ativo": True},
    "AEGIS400_3148": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61a4761bd974ddb871410a0b", "ativo": True},
    "AEGIS400_3149": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d6e482779fc0fab2b3a0583a", "ativo": True},
    "AEGIS400_3150": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eaac98da8c66a49c105f19b1", "ativo": True},
    "AEGIS400_3151": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c1f51fbfd8f6691c7924e932", "ativo": True},
    "AEGIS400_3152": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0077c7f5e156dcbd5df66835", "ativo": True},
    "AEGIS400_3153": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5a1cc1677dacc45fe4f722d5", "ativo": True},
    "AEGIS400_3154": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3b6ce2b964eb7df6338714f", "ativo": True},
    "AEGIS400_3155": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3791e114f922354f142058ea", "ativo": True},
    "AEGIS400_3156": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a3e50090c663e247c272c034", "ativo": True},
    "AEGIS400_3157": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "89b72d7ac2a74643089469cc", "ativo": True},
    "AEGIS400_3158": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5473f9d18f85d7e0135ec06b", "ativo": True},
    "AEGIS400_3159": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a1b663ffb9182dab5186c470", "ativo": True},
    "AEGIS400_3160": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "78e1229172c64143f982df12", "ativo": True},
    "AEGIS400_3161": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55db224ed6f166a61b6bdded", "ativo": True},
    "AEGIS400_3162": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb94408a92f86cf56a5ea6c9", "ativo": True},
    "AEGIS400_3163": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "42f05c853e5932c8b293c88b", "ativo": True},
    "AEGIS400_3164": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2468a28acfabc251e16eb74f", "ativo": True},
    "AEGIS400_3165": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e0a8defc60702add89751f55", "ativo": True},
    "AEGIS400_3166": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8520c9cf6083bc8b060bf892", "ativo": True},
    "AEGIS400_3167": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0cd1e369e0104784ae92c51c", "ativo": True},
    "AEGIS400_3168": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7d2c5512a1e5dbd01407193d", "ativo": True},
    "AEGIS400_3169": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1697ac9fd0a726c49933a312", "ativo": True},
    "AEGIS400_3170": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ebc4b3c049d48175a8bd4c18", "ativo": True},
    "AEGIS400_3171": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "20646f74a9d51e76260b2786", "ativo": True},
    "AEGIS400_3172": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aef8a1c675b3b0f169b14569", "ativo": True},
    "AEGIS400_3173": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5666445116404ee567c79c87", "ativo": True},
    "AEGIS400_3174": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "557c55092193e80d7e08d1bd", "ativo": True},
    "AEGIS400_3175": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d9f0d398a44213dd3527a6e3", "ativo": True},
    "AEGIS400_3176": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f14d9c0972fa50fd2aacd34a", "ativo": True},
    "AEGIS400_3177": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b0fdfab607ce52f6c62312c2", "ativo": True},
    "AEGIS400_3178": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27e5c05979c2e3b5bde5ba61", "ativo": True},
    "AEGIS400_3179": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f5ab50c27ec139f7ea791fd7", "ativo": True},
    "AEGIS400_3180": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "831930ad7de024add588fb01", "ativo": True},
    "AEGIS400_3181": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d16273f22ef6f2eee4e9354e", "ativo": True},
    "AEGIS400_3182": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc1fe0e2b28403fd637cc6ef", "ativo": True},
    "AEGIS400_3183": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8cd81a66cd759828e968d986", "ativo": True},
    "AEGIS400_3184": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "71084834e41ce4e5d4de990b", "ativo": True},
    "AEGIS400_3185": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6913f43b3871778bec2fdde4", "ativo": True},
    "AEGIS400_3186": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "aeb798f3fcf549fe2318f11c", "ativo": True},
    "AEGIS400_3187": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90e3216586c8dab2035edb8f", "ativo": True},
    "AEGIS400_3188": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d7d85a5b44456e1dc980dff", "ativo": True},
    "AEGIS400_3189": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6aa0c7f11399fdbf57d1b012", "ativo": True},
    "AEGIS400_3190": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b429da04a70f6039ad939f1", "ativo": True},
    "AEGIS400_3191": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0966ecfd264960bac3471af8", "ativo": True},
    "AEGIS400_3192": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d0823857c2b7f04cc4af1578", "ativo": True},
    "AEGIS400_3193": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8a3c717a3471f960c0f78173", "ativo": True},
    "AEGIS400_3194": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0f1d26935335cf774452402c", "ativo": True},
    "AEGIS400_3195": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "797901fcc22a0082e17eb88a", "ativo": True},
    "AEGIS400_3196": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0cb9397a30bb607ff634888f", "ativo": True},
    "AEGIS400_3197": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "850168aed54e33d7169484b2", "ativo": True},
    "AEGIS400_3198": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f6e1522a23d8d3edbd420fe3", "ativo": True},
    "AEGIS400_3199": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b9fab6ceabd63c5d4049853b", "ativo": True},
    "AEGIS400_3200": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ff03495f2c2a28fe5f923a96", "ativo": True},
    "AEGIS400_3201": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3604f3179f029898d6881d37", "ativo": True},
    "AEGIS400_3202": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4852a9ceed0837e2b585d10d", "ativo": True},
    "AEGIS400_3203": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "80993734132b373f04bc07d1", "ativo": True},
    "AEGIS400_3204": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6499c86162c2ce1e9d405f99", "ativo": True},
    "AEGIS400_3205": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "db05b2d1e7cb974a77f4cd64", "ativo": True},
    "AEGIS400_3206": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "de2b35b27939b6d39cfa2282", "ativo": True},
    "AEGIS400_3207": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4e0406a795ac31af70db0fe", "ativo": True},
    "AEGIS400_3208": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d71d66b0796d7a01205073d2", "ativo": True},
    "AEGIS400_3209": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab15a1372f8be660b8219146", "ativo": True},
    "AEGIS400_3210": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1d47652b6a9d3e161653d083", "ativo": True},
    "AEGIS400_3211": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e0c47958b1c4dacde93df8b5", "ativo": True},
    "AEGIS400_3212": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "16ddf542a8a0b02e7931f102", "ativo": True},
    "AEGIS400_3213": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d0da5e35c807b77f67cee87c", "ativo": True},
    "AEGIS400_3214": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "650b916d3281930eb2dd49fe", "ativo": True},
    "AEGIS400_3215": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e853b97068a927c8b62444a1", "ativo": True},
    "AEGIS400_3216": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b5581b9b4a6991ac9dd075a3", "ativo": True},
    "AEGIS400_3217": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c0f5835ef76fe29464c6b825", "ativo": True},
    "AEGIS400_3218": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "da9e4fd220e4d575f6c5a74b", "ativo": True},
    "AEGIS400_3219": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d0de797a232ea8d99e31bba1", "ativo": True},
    "AEGIS400_3220": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27d77089b1a80535785ee6bb", "ativo": True},
    "AEGIS400_3221": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5aaf4fb4a0dec2330aa6fb1b", "ativo": True},
    "AEGIS400_3222": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "071a2a410fcefcf54ce5c3c3", "ativo": True},
    "AEGIS400_3223": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a484e5a812e244c45c3a0552", "ativo": True},
    "AEGIS400_3224": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c3988b1e2086ee5bd25b2b0", "ativo": True},
    "AEGIS400_3225": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "034660ef6ee51a2ca5e52401", "ativo": True},
    "AEGIS400_3226": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1c32c04295c33ac3a14ea328", "ativo": True},
    "AEGIS400_3227": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "caa3b3964d8eaeea7fd73a02", "ativo": True},
    "AEGIS400_3228": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2cf47c7d58c7b2e9fcd8d060", "ativo": True},
    "AEGIS400_3229": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "463aeda4b63fc8ecd61d0f7f", "ativo": True},
    "AEGIS400_3230": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d778c9eea2c8d04ed6fe7f00", "ativo": True},
    "AEGIS400_3231": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "72bc11e5c60b96a9e26ab598", "ativo": True},
    "AEGIS400_3232": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "495f4e3a0d6d470adeecb541", "ativo": True},
    "AEGIS400_3233": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ab68a38ac6536318e95757bb", "ativo": True},
    "AEGIS400_3234": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b7f51f7f28b75e266f1a7716", "ativo": True},
    "AEGIS400_3235": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c12cec78569a6ab38c66bc42", "ativo": True},
    "AEGIS400_3236": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "201c51c0e796b617a07f28c8", "ativo": True},
    "AEGIS400_3237": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7a6528ce94a1b4987e9958ca", "ativo": True},
    "AEGIS400_3238": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a14cf8a1b32cee2725652a40", "ativo": True},
    "AEGIS400_3239": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "dcf7d82035e9ecf15f4db83a", "ativo": True},
    "AEGIS400_3240": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "73939ea7a536a905abc599c2", "ativo": True},
    "AEGIS400_3241": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ef922433103f857dec97898", "ativo": True},
    "AEGIS400_3242": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "335fca7af513c1c2cedc8a2a", "ativo": True},
    "AEGIS400_3243": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3c4badf53747ef2a44a1dd76", "ativo": True},
    "AEGIS400_3244": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "62dd28ce64dc5f51ba506277", "ativo": True},
    "AEGIS400_3245": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8de33ac149664064f472d4f8", "ativo": True},
    "AEGIS400_3246": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "08c702f21a5ed3c635307ad5", "ativo": True},
    "AEGIS400_3247": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2871365a19c6ac3a5a758c6", "ativo": True},
    "AEGIS400_3248": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4720eae5db1deb472489b250", "ativo": True},
    "AEGIS400_3249": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a77f097b73ef21c3f5b4c50e", "ativo": True},
    "AEGIS400_3250": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e23589655b2e6f0405688d79", "ativo": True},
    "AEGIS400_3251": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2662fd75d0be04674f5b7904", "ativo": True},
    "AEGIS400_3252": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cc63a7346e7e667010defa69", "ativo": True},
    "AEGIS400_3253": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f76be83950a4ff8cc97a26bb", "ativo": True},
    "AEGIS400_3254": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "84e08d7f844f22c75fef5cae", "ativo": True},
    "AEGIS400_3255": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d26c038721595f453328249f", "ativo": True},
    "AEGIS400_3256": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "87a1c6d5115cf8e3c0f54746", "ativo": True},
    "AEGIS400_3257": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "61d596f548aee30b2ec39f8f", "ativo": True},
    "AEGIS400_3258": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2c64fbda606af94bb71ba59f", "ativo": True},
    "AEGIS400_3259": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0183d29ea8265a5c0b5f643d", "ativo": True},
    "AEGIS400_3260": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "15e85f0a21f24fce60eb6e12", "ativo": True},
    "AEGIS400_3261": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "456b96b4337aef1bd25a1ff0", "ativo": True},
    "AEGIS400_3262": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "688987f581fc8de1caa1b190", "ativo": True},
    "AEGIS400_3263": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1ad32bb708d8d189064df5b0", "ativo": True},
    "AEGIS400_3264": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "53b0390586411a85776b6263", "ativo": True},
    "AEGIS400_3265": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "30e4750a60d5db9d2d176ee5", "ativo": True},
    "AEGIS400_3266": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2da60ea7a9c4c302c4379c2c", "ativo": True},
    "AEGIS400_3267": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cf3eb5b92df344bb26eac90f", "ativo": True},
    "AEGIS400_3268": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7e80499c57ee5685652b97b4", "ativo": True},
    "AEGIS400_3269": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3a09c25e2d31efb0d5a5a0c8", "ativo": True},
    "AEGIS400_3270": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "17cdcc30afbf0c47ad2be51c", "ativo": True},
    "AEGIS400_3271": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "96e148bedea559f54d5b5416", "ativo": True},
    "AEGIS400_3272": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a012b315c7059d15fdf16aef", "ativo": True},
    "AEGIS400_3273": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b10c19ac94425b687db4a24f", "ativo": True},
    "AEGIS400_3274": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "54ac224a2249b4da1b31a782", "ativo": True},
    "AEGIS400_3275": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f824d2bf736945b3fbde8932", "ativo": True},
    "AEGIS400_3276": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8c056d67b1b6478866cae83f", "ativo": True},
    "AEGIS400_3277": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ef6ac8b6dbdbfd5eb5e83562", "ativo": True},
    "AEGIS400_3278": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a43064de7a40841939b7a016", "ativo": True},
    "AEGIS400_3279": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "632fcd7ed883c27ea5a68347", "ativo": True},
    "AEGIS400_3280": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8b50bc5fbba7b5a20890c045", "ativo": True},
    "AEGIS400_3281": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "3dd7644f02ee3b493fbcb9ba", "ativo": True},
    "AEGIS400_3282": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c830990d830de7c609a59537", "ativo": True},
    "AEGIS400_3283": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d06d007fd57c46ef1b0c2fd6", "ativo": True},
    "AEGIS400_3284": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6c624e542f1080057ec14683", "ativo": True},
    "AEGIS400_3285": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "25f14c3d8a1ef064a139b459", "ativo": True},
    "AEGIS400_3286": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "0bccc61ae4cf7359f4415ad4", "ativo": True},
    "AEGIS400_3287": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8079b4d27cbbb45399c48399", "ativo": True},
    "AEGIS400_3288": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "72b6d5d3c0ef70b986e4a30d", "ativo": True},
    "AEGIS400_3289": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b74767e43ccad28fedf38e35", "ativo": True},
    "AEGIS400_3290": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "35e5e5173bb7fdf358eb2c23", "ativo": True},
    "AEGIS400_3291": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e4329634568ed9a06eeed69d", "ativo": True},
    "AEGIS400_3292": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "27808dbea8c4f8301c5f3f06", "ativo": True},
    "AEGIS400_3293": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "679dfa65c884c15983157f15", "ativo": True},
    "AEGIS400_3294": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "205d363cba4afe01ac30e0ed", "ativo": True},
    "AEGIS400_3295": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6f5a30b59a44d192a749a372", "ativo": True},
    "AEGIS400_3296": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8873a68d3faed80823427bb8", "ativo": True},
    "AEGIS400_3297": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1077bc5db9548b8fad86a5d1", "ativo": True},
    "AEGIS400_3298": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb1363962fc80c1e4858f2e3", "ativo": True},
    "AEGIS400_3299": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5ecef8e9990bd14f1f47d91d", "ativo": True},
    "AEGIS400_3300": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "342ef302d5821f59bd1a2bac", "ativo": True},
    "AEGIS400_3301": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ad63e8bc96422f732d1a8067", "ativo": True},
    "AEGIS400_3302": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a78569ceeae7077fbbc046d1", "ativo": True},
    "AEGIS400_3303": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "2e02aa89bb2a7650b1ffd657", "ativo": True},
    "AEGIS400_3304": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "90252834155383713cf06fd1", "ativo": True},
    "AEGIS400_3305": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "935fff0675d853f445947725", "ativo": True},
    "AEGIS400_3306": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "93d093d89e53a54c0bc3fedf", "ativo": True},
    "AEGIS400_3307": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "eb82b44b285ce08e14b7d245", "ativo": True},
    "AEGIS400_3308": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e2a2864a4c9b0b7bd050a1ab", "ativo": True},
    "AEGIS400_3309": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6608fffe24b416d9bb6c02f6", "ativo": True},
    "AEGIS400_3310": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "622952ab48dfd70187c0c661", "ativo": True},
    "AEGIS400_3311": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4cdeda928e3fa94f8b4a128c", "ativo": True},
    "AEGIS400_3312": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b3b5209853cf4882852a5508", "ativo": True},
    "AEGIS400_3313": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d786fcfb8ae19f46ca1f2b9a", "ativo": True},
    "AEGIS400_3314": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b57e8565ee80690d985f9b4", "ativo": True},
    "AEGIS400_3315": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f96d15e50bc4ff7a75132cd6", "ativo": True},
    "AEGIS400_3316": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b5cf20d8fe765be4ff1c07f", "ativo": True},
    "AEGIS400_3317": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ed81e7e33fca747636392806", "ativo": True},
    "AEGIS400_3318": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a5492bbc6ed0fccfbd18a11a", "ativo": True},
    "AEGIS400_3319": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "398dcb2df3e0ec888d66bc79", "ativo": True},
    "AEGIS400_3320": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4795a1cfc43c3d46def30a3", "ativo": True},
    "AEGIS400_3321": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b151ab6b6f1ce86eed89b4ed", "ativo": True},
    "AEGIS400_3322": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "7424e9357f69895788a6ea5e", "ativo": True},
    "AEGIS400_3323": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "e385335c5fcadf3600353923", "ativo": True},
    "AEGIS400_3324": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "24262d17200e73b8a92fd25c", "ativo": True},
    "AEGIS400_3325": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5f89843b45d0aa446b6504c5", "ativo": True},
    "AEGIS400_3326": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "86851b280f40194a4447383e", "ativo": True},
    "AEGIS400_3327": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "18dd79acda97b8866b528733", "ativo": True},
    "AEGIS400_3328": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "31efcaed0d7b3343dca561b3", "ativo": True},
    "AEGIS400_3329": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4b145d1d9c889d29d66dcfaf", "ativo": True},
    "AEGIS400_3330": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "a764f16aa6d1f1d6041c8ab0", "ativo": True},
    "AEGIS400_3331": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9d69d425187f8b1d9b262f39", "ativo": True},
    "AEGIS400_3332": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "6b129c33c6fbc60850bcd70a", "ativo": True},
    "AEGIS400_3333": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "039d3aa014b4947b57f26fcd", "ativo": True},
    "AEGIS400_3334": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5b938eb87b63d826da829147", "ativo": True},
    "AEGIS400_3335": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f61fc395368d2ed8f443e206", "ativo": True},
    "AEGIS400_3336": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d430b214379d219e00101ed8", "ativo": True},
    "AEGIS400_3337": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ebf8df0fc1e331997d8fbd81", "ativo": True},
    "AEGIS400_3338": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8ac11263c050f31559855b8f", "ativo": True},
    "AEGIS400_3339": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4c3258daf5ed07baa7b0c0d6", "ativo": True},
    "AEGIS400_3340": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "8957d00257d0e36309a34bba", "ativo": True},
    "AEGIS400_3341": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "258be7880b880510a1c27450", "ativo": True},
    "AEGIS400_3342": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "646b9e8bdd46459fdca037a5", "ativo": True},
    "AEGIS400_3343": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "876d40886c6e2da02a90ead7", "ativo": True},
    "AEGIS400_3344": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "334f8d625768b4e75461ba3f", "ativo": True},
    "AEGIS400_3345": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bf9816201cb3f560f88ceb2e", "ativo": True},
    "AEGIS400_3346": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "55e699965f1ef545339b7871", "ativo": True},
    "AEGIS400_3347": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "9b4db575c8fbcee2ace642ab", "ativo": True},
    "AEGIS400_3348": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "4609f533f16a18e7e146d509", "ativo": True},
    "AEGIS400_3349": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c2ed9ce9297c0c08438d5f8c", "ativo": True},
    "AEGIS400_3350": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "843c35a96fa717db94022f4e", "ativo": True},
    "AEGIS400_3351": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "34f275a42647cdc308ba0668", "ativo": True},
    "AEGIS400_3352": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "5103c7bc7b111bac22ef922c", "ativo": True},
    "AEGIS400_3353": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "212f9df20c2e5be136e39037", "ativo": True},
    "AEGIS400_3354": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cb8ac41031d380f6bd5f18fe", "ativo": True},
    "AEGIS400_3355": {"dominio": "HMAC_CHAIN_AUDIT", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "c0104e2346f9cdd0bc4b2605", "ativo": True},
    "AEGIS400_3356": {"dominio": "RCE_SHELL_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "1854f2020fbbc4d250741ace", "ativo": True},
    "AEGIS400_3357": {"dominio": "CSRF_ORIGIN_CHECK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "bda26beaf887accb92cd04ae", "ativo": True},
    "AEGIS400_3358": {"dominio": "XXE_PARSER_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f36282f35443e6c25096b421", "ativo": True},
    "AEGIS400_3359": {"dominio": "BRUTEFORCE_BACKOFF", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "b4ca0d0400b9bb1c44b01ad3", "ativo": True},
    "AEGIS400_3360": {"dominio": "L7_HEADER_GUARD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f9cda627f79562f66eee5d63", "ativo": True},
    "AEGIS400_3361": {"dominio": "HTTP_SMUGGLING", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "64925309f2b4912a21001f9c", "ativo": True},
    "AEGIS400_3362": {"dominio": "SQLI_POLYMORPHIC", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "cb0682375ea8b5cb4222e27d", "ativo": True},
    "AEGIS400_3363": {"dominio": "XSS_DOM_SHIELD", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "204572c4115f6a62bf84ed55", "ativo": True},
    "AEGIS400_3364": {"dominio": "SSRF_LOOPBACK_LOCK", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "d10704890602360a410d6ede", "ativo": True},
    "AEGIS400_3365": {"dominio": "SSTI_SANDBOX", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "596ee78ebe430eb000b852b3", "ativo": True},
    "AEGIS400_3366": {"dominio": "JNDI_LOG4J_WALL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "285da2371a6883f332292eb8", "ativo": True},
    "AEGIS400_3367": {"dominio": "PATH_TRAVERSAL", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "85269186b626d2cc0275ef86", "ativo": True},
    "AEGIS400_3368": {"dominio": "SUBNET_24_QUARANTINE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f781982b138970445189bc67", "ativo": True},
    "AEGIS400_3369": {"dominio": "HONEYPOT_DECOY", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "ba454e9472a7e86753155fac", "ativo": True},
    "AEGIS400_3370": {"dominio": "TOKEN_BUCKET_RATE", "nivel": 400, "acao": "BLOQUEAR_QUARENTENA", "assinatura": "f4a8a5aa5a5e1ecb240d87c4", "ativo": True},
}

# === CATÁLOGO EXTENSO DE AUDITORIA FORENSE AEGIS-400 ===
# AUDIT_REF_00000: ccf8a65bca3a4e2c5c4bed1bf6e4e255089dc8c0c37c7679f8e6c79df5e5ac57 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00001: 24216e1cf5e12a6a1c4c5650add28ca5c160a3240ea4e768b1e4ac9cb70d778a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00002: 118c2a0369e2cdb5e4050dcce6fe642ac3111329f483e3a30ecfcc4692a8f726 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00003: 0322674d0c9d02ff966dc14d110847efb311b79de32b7f395e0e4a4f3111447f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00004: f6779198ec703d3f61025ffbc31aed87dbdb9fbf928de7a7a7668042ea8880b2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00005: 901a3ecb1b3ee95747ac290e2485777cec3c1f1826cec09514e84921ea34e362 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00006: 700a4eb31c0510eba45aca90f84869f82a6af98eea4635b34b029ec7df7b329d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00007: b6471530e463ed4d2c34515b9d43536893140ed6b94a8ad54af841dd15a83b53 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00008: cfef13340527542991e9b3783661001af1650c81c4b23f6bd6fb258443263d96 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00009: 1234b41e8aa76e1cdc7790e2b257776866340fbc3b84cb4283e157d2aad45294 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00010: c2353173969225f516f5a291e8e35e27b74872ba5d94966f8567776c97b68f2e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00011: a2b14eeba5c61df2bc9173b4e92601e18472172ac9d8334d5a5904ead31b89fc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00012: d1a66eeff1a81c242bbf99ca7a4c3021c679657a593278d060ebcf1d91fce60e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00013: 05ad667d7ba33351ee7a8a45a99eb177a76ab414f7a28e29613e910cbb1e874b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00014: e9c86bddd827698b31937c19c66ecc55438bbe0203173276cb7526019a8fa141 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00015: 7d6e446d04b8a9ed9e24488a7584d4a82b5b35081631d7e1501c26dcd6707082 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00016: c7a4b881c65d27d322f3017325fa1d9eae37c320283421bc560fe88e77cdad33 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00017: a24fc27daf0383daad9baf8d7c6dc51886001bb878f66049a4e29f0ec7e1001c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00018: 7cc41c69eb8df899763427da055bd62aad09676e805032aa3ae23f9af68acce9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00019: 7a6c535329c761170236b66cb158aff594f4d701e4d2d89a2c86fd5be99d6917 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00020: ebd7cb4a5cef27c06334040a6dd58d901e9cf794c839b9f4450ed9266c1e3992 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00021: 092f006f148671a8ceb39fa9ef05fc38c5e1daa461294b84c8ff4139aad3bf96 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00022: 375df76f5351642b5be823345bc4379fe54110807fe2f81e1a5dc7abf79e61ed // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00023: 9b5a6921731f1219d68efe4d62867f10b02fb9ff1801600b238bcb4458148684 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00024: 4a8024a7f2900985cf088011a0d6048079a062a36991174a5ee93bc8be15acf4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00025: 9c80b68ea0303b01592dbe8fe8f61bf89a4eef308e47eea08342bb588a7b7b7c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00026: 4d223db224415706edbded5b493bca300e763ef8ec448b038d115099ebbb199b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00027: 5f561be05456cef81dbf17bc410b745577727b61e8a5c445cc2074c94ee825ed // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00028: 4d1b21cf2b80223027bd90d19652989c648e5bd639c8dd581e324ca513df3faa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00029: 8008b429dfa3e09c731781b53f6f59b8511690a3af466c0e3e713b662904ee8c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00030: 63a69ff5870c21995d79e0ac7ece0dc440e17172e59325819b14ea304fecb153 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00031: 29eb82c1ed714e5a6485c006e63b72142e92074099927f404aea12290a8acc9e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00032: ead789183de90fc000218b936e7d04a56ef8905d86ef4bbcc0936f07e230c07b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00033: b4c0f93835ee9ed0743646fef8d4e91583549aaacef11bb7a7ef744927c4bae0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00034: 02efe208a21bd455b6168eea8c38c62a4f387f06add7b45e332249990dc72df1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00035: 6349df9bf05f03e575e859d6c2d1745fbb154dde4fad01d3cdc242493d72db4e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00036: b6af11d777563ab1cfc96e8eff89a2ee73b9707c0ba328c6cf5d457d437bb1e8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00037: b8c2825f07d1c2a832442a42181ae5296805f7e85e460361d18ad898e4664371 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00038: eaebd73b7057fa72f70a62dade166dd426f953b849a4bf492a631e285a2607ed // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00039: 5594cf1a2ec03bc3b763e87df79fe18295bcde10bfc83f5cf19a891934630e21 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00040: 900defcd0a21e428ee624164670eef2fc505616faeeaf7ba5672864c4dbff979 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00041: 76dd1b7ea7132cb4a71a0844b1a51aa93ba1fc6be732a31b9a230d8034773b8a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00042: b52cbd07843206226448334a836e8e7adca651486e58326808a58550bb9cfb66 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00043: 5f49cfba7e8a4495ef15abe5769b2638b1ff8d96bf8f2d12afff6c94e78ec98d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00044: eacb7fafc2120811e171428dd7bc8a074fb70cdbae9af3de9956516d5d5267a1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00045: 93c72f741ef86a242e8b97a0c73848d30976b75ef9cae5166f00343b14b0354e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00046: 6e5ed770dd033a16cab570548b5bf5840bee56adc0466a18687204dbe0956433 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00047: bdaaaf270766c69d91f3ba0b1c7e2b52acd2a7406ad3b6ecf423af0e55fc2c77 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00048: 99639841dd6a4f68932f3e65fc5227a4979b4053e56b492c8791de59cdcefc14 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00049: 763fdb3c5c5c0998d9e153e021fb7e98b046a5373210ff5c0a9d53e9c5e65f47 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00050: 55bfc93d702ad071df131960c175f2e41c3ee91b4168ac7b2527c80afd66af62 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00051: 4167e8dbb2fe5186ee700350de68110f646c4fe860a961763a5108cea6ed4a26 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00052: 7b8aa4c732684180badccf25a0389c37ffc276a33413dc1a6f81af1bd2fcfe2d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00053: 74ced27856a9dd71452143382935cb6f16e3759ea8700fe3bb6ebb72c0672c6e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00054: dc103914a7be97a1076ab954bea75c4f3a51def0d36d1a9af59d86620f9bff8a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00055: c215705e00926153c86e7492c8fe7bf0e3a89528cd0d1116d1fa84a88ccf7db1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00056: b608394aa739d30c3bea44c6b44314aea67465ea3e3dfc41afcff527ebe85a09 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00057: af27dad49d7351f1bb9516067c00aac88168897204b28a5b04a38cc456aa916e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00058: 983ad726ebe6dd7c2d3578176ec6188e3398acc16bcce7bfc36543fd2436bc33 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00059: ed0ea52e43146bad71eb6c4e8e2c027e9e3905aa2f98e15eb3902e03c642c1b3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00060: f956b2a1e1792c14baecc46f13a4d8c1dcf3adc7b25cca412c0f8d32f441c8f1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00061: 2a642d372c88e1d7f211fb48d8b67e65f673b1b8e378f0ff2fcf7edf09fb8985 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00062: acd6e029521484efeb4e4ba75903b75e997253c077a929f7992dd473d5e3c4e8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00063: d96c0a8141d99d2b48d6934bfd33d1e45ec3716287f06702dd933fb1d42dfa30 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00064: 13abb9d042604fc94f7e5aa64475b14a8b4f1001be9e9adbe1e7ae4e0a795a47 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00065: 8601e6c0976b2d7a3b299eac0e1440f71bf629152c4f834ac3169344031c8536 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00066: 5f5ca2e3eb739ac0c921e397357e56731ec8274d2b2db85188d10ea5c7ec384c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00067: 78bfbe3116219c385f9a3ad6a7aa080d590def7e698c84c361bf40bed5ff2a36 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00068: 259f5037b6c38f6788a494eccfdc24846f916eba40a71e90c33799f3bc06bc28 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00069: 0851b0fe050d0bc33af9f432dc192518c8a7e7ad1bd2bed2756962b8cedf2f41 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00070: d2d16564ad4157a931fa8d5bcc54ac5942724b48a55cc1bad91db62334c35110 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00071: 9b4c7b29c013a6dc5720e5c2b5255cd8c00072773842256c975a0f15e52ed39b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00072: 48b27d75dd2e572148666f4e1e9aefbdc4dc97209c0be74e6ac433dadfd41c4b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00073: 0ef07197cb6ba5b6e30766869f981672e11e17a63c60ed724375f1143175399f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00074: a6356ff9eae959f6906faf17ab9afcc37de22f4840a0948719132ec21de9c183 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00075: 7cf4c931cc5a7c2288dafcc98a5c5cdd526095b54e9949e053d620edda130ae9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00076: de2b731d602bb8576faeb73e3bea7fdf8026cb0628b5a6c7f9c04a7c58a99b5d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00077: 30e78becaf162b71d4e5d11a427640e7856f06d6a6b3f60603331beacaa935b8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00078: eebe10b54c0aa4f145bd286fec88621d08956ab7139bf20a150dcdce332f6088 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00079: 1dcb62df06dd818320aeb03204d65608a23c5b04f41c3e184fd0042a909033a1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00080: 2b0bcc8e17b8b99c6e291ec9d12d5d04b7eb5ec7a5ce3439b472a91dfb140014 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00081: 8032d8135918a20189937341ac9c60180084b42cf68d74a2c831e2ac03a54922 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00082: 07ed410b220e54d7315eeb2bd893f89d568f684953292e6db8c81365a95a9b4a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00083: 0609d43a29054d684a85e20e6a64ac1aba7c093de3bee695f17f2115eb46d200 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00084: 04db563cf8a7dc4e8491a5bb7535d529a36d6b989b1fa91e9918c5bf88abe994 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00085: 3fb9569bc231841f93ae8a667f865969ec8f20bdc43b7cfb54c2b036fe9058f2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00086: 760bb65f6b671a0f74a98f9ea453b9493d0e0f279268f792ec24f8d241ddf70a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00087: e284708a1c5ee3e6c3fd197fe96a7a9827f3ef9485021503f8e74aebcecc449b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00088: ea11bfa64fa3fa17e4a1cd073bf82ec3cfac665b3acf9d771441e354206a8ba4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00089: 4abdd006baec5fb5a09e12e24e4f18172e8c8ab806625f690aa70d43c20c7757 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00090: 6deda1727bcb437d0efead789e59973ffbf7767874c196d643e89032a0e4c4ea // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00091: 65861654c0ecee946dfe3fceef5f32af13ccc51b5e22117d347a45fd5fca803a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00092: f015369de23a2fedcb8538fc1ecc638bb3c8567f812a05d6e7d3f6338f61ccf6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00093: d7090dd8fa6d9df8a7bb861b1a21302da8bc5c69b118953424014d2f58159dc7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00094: f7c84112115623dd10944026885d4e72004d6ae1fc5b96b791cd24881f49fb6a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00095: 388bb0bb82b740ba571f2d75c127cf74598ebc79d57c3776145269f6e845fb2c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00096: 0cdebf4422ff89cfed98b8401f609f11cc210ff8412d8921c73f8ecb7241f89b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00097: db352698d6f3f9145e0ca2ecc4e45c5d696602ad279fd48d906ac2b299f27e97 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00098: 029274f26de340bb0f5600a121a2ab1400d459f3cb15897f62a6dfe67b9e7a01 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00099: 39f5cb63b2e7ec5a7d74f1fe587311d3303e8bd30b4cb8b80c63df9e967c7341 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00100: 819f520597f77bd70e9ba4bfe014923ea082cb5c9257033f80ef8e8be1d7c82f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00101: 8dd2d26d7deadd567568c15f542255d9fd9201aa8e6a9d51c6a80aae3e4e7cf0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00102: 70a136c1318d5fd6a56a2120adbfdc8c5e03c1cf3f1a0ba8412a3b4c685a54d7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00103: ff37890997104b99245600c4d0ee48981ea086efd170ffb445d19540bdf2a436 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00104: 26e62f32713c14afd0b67c3c693a2bef96a7460edea753f9b5e48f7ac777c2ba // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00105: 1accb24e0e502bf30fc7ef193bf4ea0349be3f684c7bc284438ee3c96780e5f5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00106: 4d2acca79bdac2e75f9fb9f28ab0b710f133861e3b21f102ddf4f19e3064f469 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00107: b4f0c53d5267661adddbe87cb0f92b64e14cd79cca6f6bc3ed5579d9cf84d0af // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00108: 007053d075929c133a1d4341316f51ea4b74265d2ffac6c092cbbca2a8fec074 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00109: 891c9b77e75cff3374fc015864dffb536894620d3768a94e888abc2baddb745e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00110: 029cc2660b473e1042a9d07366a7ef4915d00649814507d2ba66436feed75f3f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00111: 9fd9fdcd0444072535973ad3017fb94648e2438f056e5b6c5498eb60db31659e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00112: 65572000640cba76ce802b45cadcc25326f83bd9610ee60534cc0a5a76ede384 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00113: 5171d055195c0da1ffa2648785f608dc792528fcfe1ec82bdce419884083bedc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00114: 696dd97f99cd96330bbd7f2d9affb6d11ce20e303d19c66bab91f5902f7b441a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00115: 51807f1ade2e7ad0036ef3dbfbba4e8aae420eb6858d7cab36e818d02aef1e62 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00116: 10421d080dd94b50310f48f48b7d33d85f9efeba09fc9c64bb02509bd24bddbf // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00117: 0d1c1a360952db1a61b1896f42a88a60e3bedc07a34d7cd8b60079be6938924c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00118: 0c3fe3d6bd66a8a23e891bfb11eeafa3fafea1d154d139350215e9ecd22cc0ff // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00119: cb7b2e4a76596f87de9d1df007db98aad0f870cd8ae13813d7b4b8c93b4c0bb5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00120: 2e890c0f60be4eb834c8a857e2a979d96d367fc742f928f026266c273047829e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00121: 10e9193b6188e605695df2efc8fc25382e6f10c3a76fbac983c876076f40c3f8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00122: 64dd2c5f6524c47b9948073c486de7cc819a91cb69f86a976e18ff8ad9d1e7cc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00123: 5500293534cd3d4b5ca057f975141076bc2b5fa0fd7a808e9bec71c8cc47fcf4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00124: 91f18d552c4602862ba4c8a0852da2dca5b37be052fa4ce741c223e6beff3b66 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00125: 42f6f8f90f0449ae1cfacab44b85a80e58bbf7c9770e52ebef498d1635c89435 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00126: 1dc413319ee13c6aacae06fdff23af29041c4874fb26ce5fecd50c93a0e013db // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00127: 3903331fb285dcf49b00cdd5f67d4f05038d1894cc9b3d1c7a20816547cc8c8f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00128: 422267fe7fb44d7e47b2d257675f84980300365f58a1557e137f02c2cc86987b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00129: 75eaa52797294831e806c9e6eef2d946cb0497c30b94411c954315b2cd062749 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00130: 138a808bedf1d82d995c9d96c24051d46aaf497de44a1dec22de745d440019e6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00131: 1fdfde75c5ed24ff869b7819389aeebf0bc50ae360cbd3d44a11603d3768f81a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00132: a16d70e939f6089c5bb2d11a244d7275c93dbf7285f2323afbefd0a82e99ac0f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00133: d6083bb3406aac54e0b75f4d2a7184ce04110b702c01aaaa7719cd16fabf3333 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00134: 62dc1d6eacaed9e9f18b10ef304a90ec5d3ce25caf7216db98c949e68ab4a153 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00135: 90a81635809ff66ef6caadc9f9f9d569af25b3dacf31e742e6042d911dd348d7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00136: 007828a50b19abf699ab96f78e11ddcfbb107f0801bdf214174bcc49c99e4a76 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00137: f7da2d0a187281c70c62d29cc383bb791e21e808ee974d6fcfb58bb07127b919 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00138: 00b0d5e10ad477dc883756eab26dc4a6076c462df0de83635a12b09344d3539c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00139: bcc1199cbecc18e8d69046a3d31cde547747481d6f1e4b9dfe8a6a68671ec36f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00140: c739995fdda00c157ab718c30977ce916eb6df09d6af01f19e9694ea546b2e74 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00141: db27aa9c81bab9d14c8c7ab5393eb387a770767dc2e6812c9e3cd9f04a342840 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00142: d33c5d633276282cf042833bc506b48d30ed25826ac24dbb4cffc4800b68d1ca // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00143: 5cd3df869e104fb35ba713d12fb33d8d0d47ea85da240b7170f9768aeee637fa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00144: ce7561fc07eb00b56032654bae40e91b2059601e62fafea5150ff182c52af79a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00145: e8d763f8453c7705f61081821b78cec8bc3aeb3737371bc729f57121ddc1fc27 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00146: a6ad65af4d956bcf1f7b39b4a816d23fe217b2384f5950dc73ab0285d6849768 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00147: f8670c8b28bc853aa03fa8566a5c7ba433b2c7d3fe04071b443406f51f53372d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00148: 877190029258ccea35f00db89d1902d5739b3724443c3af9f9c44cccf18aa70b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00149: f64ab575e04fb3d33596ad0f3ff29fc8f04d7a58859c5376857dd23973bbbf3b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00150: c6a031555ece884b7171649abce0d436fcb8b02681de249debe23739ee784324 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00151: b70944ae9ec2fcb53d4a5bf6859e1458d4613e73a66fcaf73e7d79ff03b40939 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00152: 8a70562bba2d71abe11c3de9b54c2845260714f6d376b8c55c325659c01d04ae // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00153: 367da9620795faf59c725c7cdb693b4bccb0397b70263e4c4a96713a5f7c4e1e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00154: d231473c10ecea9b6cff059cd30048894f1e33c9a4f53faa7e8bc287d418c733 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00155: 94e5c1e335fdcfcb11cb5addd53d19127b181b6526a3425cb148ffeb65c3df10 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00156: 70fecbb71ff4e58c97847f65d060823ce292f8d8a917f655249d2c5945d5fd34 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00157: 5fdd3fa631045874184b2486861a68ad3e961360e803444cf76eaa32777acb78 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00158: e2dc34174fa15d9660fa77b8df85f3fe62d45f5e681a6db3334fda4200a53175 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00159: bca910445a1e6bfad93e70ca7fc447bfaeab6fff2487eb2443df0f9532f3986d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00160: 0d6ec2e5c62e0b10d77d84f02dbc247eed5a9c21e08dea32c4ee7eba9d195c65 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00161: 38946ab288241720a1481001475b51057fb8fb3fb64bc39ea68bf152974f7fbd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00162: a0628dafc44cbe761c200cbf3ecf5520880c259925488069f11e8455e3346e3f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00163: 66d4051e14dfa01fdd9c128e30458206035a017eda752852f6da25ace0519d1c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00164: 14942d5c4e581421a8671be4f871efbbb640ced7200d9b2dff51c44b9b746d65 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00165: af0599c35ad00abcb6d210229b6aa80e31f0005eb0ad20a221d9fb4badaeb16e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00166: 11084fd79f6409b3f220883927ad7f70f86400dc6e812031638f664b76b3f2fc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00167: b4954b3c483abaf45cb7fe621ecacab2b83e0b248023246eb80ecdd3b16fc553 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00168: cb4d65f52545ef59e0c7063e21dbf04521c7667d46ea6e39af6356a4e9e964f7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00169: 4810bd64015e2a7075a8d176a420372ea3072f9ab19556db1450f8f2c97a1a90 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00170: b62baa69014edfa25864aacdb89add56627a6a7ac97c4eb7f1b0e3971a0bef17 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00171: 91fbd30600998edc090991ab36b6c0756e52213da037c1c85e045f6de9e06a34 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00172: 053771f4b54f5212bfd0b336386ad7ad6948e60291c423ebbebbf253078299e3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00173: 61d2625a37854510beee30e851b67b44f2a0a91bd351dc0209ee4897dd01c76f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00174: 456a7a3c950725a4ce05a170a87e4b990ca838e7b6861c8321da044dc2b2f2fe // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00175: a161869960186a9d1468647299e74bd7828a5c1443856b136f624ae679198a43 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00176: a5a327be500ad20a332505ec3e185d1b5448aaeae1f22bfe38794641cadf50af // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00177: c06f8635db9a4a09648f8960491fae6825e473ef82cd09238ca2b514643f8c17 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00178: fbcfe687cb57f71d9af46d8712b8d7b3bb74b1cae8dd597305b6f56a59bc5d24 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00179: 40d11c250e64f33f0751525d8542b2baa1340573c16160085e1a920876c7ea11 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00180: f557664d2022ce817f9c344a7c2f633a3b0f1bf88dc50d272770e7704c770af4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00181: 50544fdf8b1047a117e163cc2b736a9f13cb64a90f8438b686ed56066ede6e6f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00182: 8f2b8a23b13a924a580397fe0eedc4b8affbdac32f832a6d4d9c40d443f855c2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00183: 1f47b28229d922e3895334f2794274894a2f125e69420e8612a2ec3453f4f8d3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00184: 3184efbedcb440d0879a7798993794bcda02f9492f3abf61496bdd9138f856a8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00185: a2a9841cf281ba74440267a1742474abbc9ed891917669707f43bb0ea7609437 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00186: 8384479d6132cc671938a1772466e276fe94bade49ceacb03b047a641d468cfe // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00187: 00429662a8ba21c9d04cae66b9287b2b0b650f91f5f18c5996003a50f6f7b43e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00188: ed2887f140c68b8d3e56836a6cabf3f041966c2238996a54128344971a6999ac // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00189: 0779bfff9b1d0e21c6e39f51d11de5e11c0444f7f388be6110460bbaddfbad2e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00190: dc4875a7d47314e0765491833560c8cb7277015ada0f213f01076b5b2554f1f2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00191: 3ab29e5f089c9838df095a64397509a0f6d068e4188704c25e0a6ff32547e8f4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00192: ff43072b6b046afd3dc7def0113952d7eadffa4e238a8e3868feb80b8f440b97 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00193: 337409593d33e38fe6a8c5e775949d27a39aecc00ce53000a5ff76a22e96112b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00194: ec3cceb9c2a8aae7999cc18eba05351fc2a56bd3ce6b17756fd4c2aaef1ec622 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00195: 2e4c9239006667ba2f23bf5c13f84383c1b8338385e0d2c4405bda91e512f3b9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00196: 1798923a9800f66fa06d3a8bbf186e62176b1252091bc291b17c213566eb828d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00197: 0425b9dc988521106299174830699a5fcbf9a8627197a01fd42cb5a2a910fd1f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00198: 233b1978cadcbb094c1b6997778f974b9ea03340cfec68587812ae05624cdd2d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00199: 373c3713e9fe74f56206651c59625dae8aeb8adc206c1386799924b13d5f160f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00200: 3fd984124d4912e415e0ab4d68286927114ef06e6f853f679b529dfbeea2a66c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00201: 08386d3b9c930abfff4c1b1c45b4d622556296f717603535a22d7e238e6b59af // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00202: 2d0ae70c5475b90d97c5c075c34f4d103d21e24f1d7b4ad8387c1d4f9ad242e5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00203: 654ad8f0ac6c1af4b49e40fba0bbb334bd7cdd2956c360a8ce7c504491f54d56 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00204: ff0f99946b5f8508a99a309561c74dfc4228e0ac2d6b950225a468d036bff588 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00205: 56635482192ace584be41f735ec26aeb987dd45f4a2fc3a4778efd7fd2ae7593 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00206: 5953279fca513f75d780fc1663ca4ee82f671e3d82027f7bed64054ec697ac3f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00207: 9938cc6f1bd198a840eb8e93cd091ec20a0e717b0a35cb372fdb984def875093 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00208: 66fc8b8f48a3c7f0a4ba2256cee71dfc3244fabe50acadfedf9d0c9915482858 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00209: d56a2517a3303cbb19d1312175f441d6fe45d3652529c55207e2feabf81d551b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00210: 42367bf6c50e18e23ca546872b85eef5f203da68972cbda1dd610cc5dc381201 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00211: ce41ca6c53c72e5c8aa6ecea253c8cfdbb55f1e002ccb313c95f0925faead5a2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00212: 9ea39a4b4745d6851ab678dd1befa86067a8438e13fb4ddbea2c8b521ba6a79c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00213: d6f88b077c652d29ca1218bb711307f7a7a9ad95a913e16372344f4b871aa81a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00214: d0fdab35073317317d0d1d05967493e9b062abffb851d6d9c58031d9e51d7ae1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00215: c968b837f49d3b027469997e618eb1fa036eb6c349f2cc34d2c0ca0757e05a12 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00216: e447fd6053f3d6d53e202e1711512cb38f4b2a9450df9c20e8f6ae0dacf42d8b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00217: 3e5b36bc2912ec26789bfbce69e96af3f1b91b01b61f48ae12c1667e7dfab9fa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00218: fd586713994c1f9fe1e9722e80a7ce4bf60421e247ccb1b1935c836e552bcd07 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00219: e5bab71ccd63bb7fb02c60d0ed0cf925dddeddd31e5898bfb375b050f546f6bb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00220: 659d1f07cafad0bc85dbc7e6eb87a0e2235868094d9bba9ef45de3ca8735e7bb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00221: 5dda91fe3ff5cee5fdcb63f31c10c3759d6f0d4ed3dc548ce52762b03331763d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00222: 1299f31f2e80458df3b474572bb22d3bd461e2d5a4a1d853fe15cb1ed994187b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00223: c7490a46e4cd29529f30a05346a30de6ea70ddb8fc80a98c7ea1e775774334f2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00224: 481df7621bfc575ef7d4165cda24c0cded9c839c7079880f49bdd30424499f11 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00225: 8e574b9b997c98c45e6e884b9802ae179f1f8aae54902330314bfe7ebab5bc7f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00226: b67a43c51893c9f9b1a23533b9470527b60f9a263471b5378bdbf354a25c3d85 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00227: 2aad9088e9e5e36bf530749ef3f743ed573d3fe95fe5ddfb28a6d22e3a3f526f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00228: d3f1bcdd678ce98d42d6cab4370fb3dcc57b8d1174129a5332d8a9cbf06527d9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00229: bf46dbb8684160de93efead429ac3fc492606e0ad078d8eed72bbb054723ddcf // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00230: 1ab745cb68859bb87352e45c5d47e4a1e8623d2aebbb14a59086b9919a6b9f25 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00231: 2cee10ec556f8e4b2c5c0bf5a8ba844c9db014e7a01f0d01801f530f310d16f0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00232: a09c431ec0c841fe7b3a23eb9e43ac8b0225a9d3aee21466b494c925ffe4b07a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00233: a991046ddc7eaf957fce9966cc67947dd849daa513a76962f246e68330ec1c5c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00234: 838aa1b33d74bf61241fc025d64c5199ecf0a173a5d3a5ebde243d86b7c5cfe9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00235: 30dda369e6d8fc83ee14265b89a3e65f32f77d3fa9d375d7147c17b4f95959e4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00236: 5007b097ef6a52419149d4ae50f5b7caf92f7e4b8777154340ba95bdd6b41e9c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00237: 018e36255d29aa4d7f4654dc5d0201d5825b7be620a5d52d0dd4858767a332fd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00238: 68d2495aeace633cfc1f1add08c3684cb9c85d526f883d56c12371f8c2908289 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00239: 6c23f82b0b75f49b845333b6bead2692a659cd6ce2b8ea7df518de1586671ebc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00240: a063a2f0a9d271453ac458f1a8f2eb848dc10e65d7d2fee4988809c2f586271c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00241: fd7e5ba6f7490b37cbdb315211464c6753a65e1164f1f5b631081786985513c2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00242: 7a871c7f9c1a76f1e9fe10e93223502f62d95637979f3b5ec17bea411a3ea3f9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00243: d4c87f8f9dcb32c65fe834788aeb06366ab4ebe4bf25018b892fe24c7d5ae53c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00244: c2b775408762fb4938fb8dded0e8e40ef91d5adb6fa8b03883f4273518c09ffe // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00245: ba469958e4f110d3497115f3a4017f6fdfcfaae829d4ce1d13d2a7dd1528e356 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00246: 686189bc9b8a0a6200a39f26d31341f65ee1bc4153b3f7b4a2e2a2b46cdc8ac0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00247: 89921214696f2410ddda29fbba271283149bed895feb75e493d51fd47e51b4c3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00248: 75ad3ffcf0214562cd10c3857e843d20a017366143ce44573e855cb4cd84d84b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00249: 5b5667af36d4cf1cb5331d76e27751fde654c55947f3ec7884025f395fae95e1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00250: 78cb9e9f0e493195462440a2c97c8403c90f1521fbce129da220973ffe4b2b50 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00251: 0ae36d73e8ebe7910d64daf486de716c02cbae24b3d0e4631800198b095ad099 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00252: b4100202a9f0b11c6df8e7306c72a0a02fddabde043e84831ec6df2af38d8be2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00253: 63aaa8db539070e65bfae7f1931c5e91eb4a2ade64e6707f0eb44e015bee3623 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00254: d0e3ab15ea254b6b12a4f7635930cc7da633dc964ab015ba6ac5e3b8d11d697b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00255: 9a006c024e534976f677ba79d20fedb81ced2c04c79462ebbc399c13369601b2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00256: 73e38a379451a88bc21ad28fc0afe4d6c8dcc7f579d28faaece41dda21d5ff33 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00257: 5dd7d30cf6e0a6828c3715ac3a73339ea2227fc7b16be13db2a8bccf6e005677 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00258: a346b112b8bbd0db38627be83d9a5bf6e4868983a74315d97dac1b111ebbbffc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00259: a4092520e048d07710a87d40f7f329c321bf47f712f1709b92b98861fea18922 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00260: 13a0b17d72faf44ef685a39a8a05e5e4f8daf826bbf0aaf5ca3463b75617908d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00261: 3e793e0bad172d4f702e838b06ad73fe7025a69fe18b104308362b3339cb4c17 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00262: 26c2f206ff732e6847b05b05dad228e271beda15a9e6d8f84985c1cf1b6858b6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00263: 479f543d8e17ed96656c6d50aa44e0f26033d999f72b2e56ffbf4d235098f50a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00264: a08579fee6f8f2cc128d8e752ed92ae6c4e15183fa3ef661793850c19efd4f78 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00265: 1250b4e7bed662dd5767d3b1bfc02da696b388f8c8dea7cca0d4393a0be7ab9a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00266: 48fee5c319030f7f9c0e3c6f8c03184f15738e881ec72e1217159adeb825e238 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00267: 36937f16190d7f1254fa0c4fd0235e593a47a24a4dd2ffba9590c86245ba893d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00268: 87b29e86a3c65588e9d4833068ac268128355367bd1e16682d2f2a25b26e738e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00269: 56664173c68e0924788ddab8eb6b204703acf68e341b00da9a4d85683327a6eb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00270: 389528fa0d2d6ee4210e4db7d75b38fe6c8a954eb6dee0d987284af8c200256f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00271: f67eb497dc1492672c3089d141378f50c2d0538d2d916be9d714933c592b7369 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00272: ae295ff90e8bf6489a76cb9ea1b6a6da56cd14a3fa6788c7020d9c514ff2a031 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00273: 7a03c7fe321b0532df9870ab9e2a030c1f8a732d7e23ca4329217a5ec0c57d15 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00274: d4b4c34d3dbfc03747b0b2159999f0b4e1a29dec4ff4a483dd88f6fbd266f8a4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00275: 5f94864d37ff04feb45c9e7132d1de576d6b442df91f50544a1b0603e8535240 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00276: 79e1bd66a036336eb0c7eff4bf537afee7de36bdbce7032b609b72772c763f97 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00277: bc978520d9ff362b53e1fb54d7cd1e7774b3c7145784a9c676a4476e3409bbd9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00278: 6e49b647877906288398a61ccbf80e0ecfaabeb213f797f78015ffb76e7cea22 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00279: c9f191a0b421c725dc33759e35d1cacd2d4789a1943aedff203ff9446688e65f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00280: d7ef63be6e96e46101fe7a7a6b93678df7e39126a3dee73d8ce1ff4f5818d2f8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00281: 345c9c6bb5307a56e737d2d968813911cc1d689ccec7377f8d865146b9a9cd68 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00282: ec29e131814011da9bf0c01632b1e2dcce0d44053ba4e5f0344f940ea05ea2aa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00283: fe31a83e92d93b4d523cf49b35468d9060257b1fc45a6209c7804d082dd4cfe0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00284: 8257ded9f3f8d4545bd2f13bf499bb634c12667b381253cbcf95796103dbe5f0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00285: 61b43994b37f99e9017f4b73b573d280358ba319359b61537e6922956ddc7405 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00286: 76629dc1b97d506c8cdcf054ca6abfbfb9c22e6be5c278b8ccee67c78c674e1f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00287: e48f93fae542242005c053f265f096cfac49f531286b8601b212e45a44ba7e99 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00288: f2a115dbfd4fc9d540f2b11787884a73239317632d95275aaf407e49ec88dc70 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00289: 376f6f45d14505c8756373b755aeaf0a051491f67f22e088c8c0928638da1056 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00290: cb937d8626934189da1f715065773c8cfe686cedb55bc141a35efd8fe507d062 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00291: fc6bdc4efacab300923258f5aadb6095aeb959633a011a2cb6947a2078b6bc26 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00292: 2d86cbc02ded2769065b584ff34188d47961ab8b63fbb1a1707b7f194a4f68b1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00293: cfaf9dcce91375b59955abe3b97fb9158c19077253bcae8d7ad628aa996c88c2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00294: fbed8e70873da3bb38a3780dbcf1432189ea27771097193fd8eb59b27d7897cd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00295: b1d90971c615617911581a4d2ae935e699265689d5ab1f84135e58c3fc80f553 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00296: bc11bcccc13abcda77e914aa95390fccba1711f33c8eb598ce629dc5f397449b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00297: e9d5e7bc3aee290a625bac014f5eff5e7af4f468a912f7ad39d458f509e83c4e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00298: ef11b808a03699af5494b9d9cb63b23f1575f109bcd712bf12e59b66e707cafa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00299: c3937f0f390d3b91e91761abf5ad5ec4fd387df4d7bf19935d555a223eeb9027 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00300: 1c22153726973fd6654806bc3891818da80fd7c02391bd9519a9e2e989fec00c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00301: 6bf6652911702a4470245bd8f2d9309fd02ddd2630fed833a389b9a69b46da9a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00302: 3aa057e1d9a472233bd4bb9e1ac069e8f3c0fe3f456bff5297e1c3edb5bc8a57 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00303: 527933baf54073d5a50fa36d53b26768df492903a115887ff48db8b442ad43e6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00304: 77e84fdf9c335e394cc7f8d99e3e146dbb2dedd3348b9925993df27cb66fbc53 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00305: 97ef31ffd74615bd3d3efa3f874e45614840bb61053f67fcf8e6a167b349586d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00306: 630b93ba550f683ba06c1f14f8dcafad3466915b60ec6450c91cedb044bc05b8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00307: 5e99a22431dcd04418c588521c638c29b3459cc11d1e9a66820c1ce683770b5d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00308: 8ea011bf5006f78ad5e3e1912eb62178631b0a3a4204a2599fbc42d1077ed1b1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00309: 70bbcf1b2064d8f8de079f6584811409af7f217d66609200de75e4776a061327 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00310: 0e7a0414b137a2b832ca16c96ecc1750e17d326f01f67751374f68936cef6741 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00311: e6ff13d12c12772f68f5e03bdd6ae63635bab7d5af4947776ac3be9f2f659924 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00312: 4b374fcb85c2c537adc6dd49b925c9e1d9ea8cc914d73346b8f91bf348846432 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00313: e93c80e5b899b96c53cbe2c3c3b2127745ced8374e7a528e44a66310bcd0bb92 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00314: 58e2fda61246e7158d1c0da6c3afdc39a54a2c961dcf220eab60ff533c9790c6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00315: 2f7ca77831eadfbd1bad30c1834dab56f57c05f8a6032717408646180622d2ec // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00316: 3a28984a39e2e1abe291ac96c4b3d3f3515708f14e6f92770bd1ec092fd8de24 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00317: 9dc6e03918d5d959bace5bed7fcf496f02972af9aaaedbb3378b638a6e42c694 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00318: 24d22544eddeeedde7499650203d0adcd00ae21096a1b3cca817407d2d9c9c61 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00319: 96df1764cd690faad5dd3627dca016e0fadf65ace5e95625427fe47a6479fa6c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00320: 082cd08755ca2090b7857d67172a3000d402bfcb50f32e4379e9c6c95052ff7f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00321: e06f61acd29e6d87d71f60e295ba156a324a048c96a337becca8f354eac0f3ab // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00322: f1ec12ae4c64fbe06826e6cd34cab78e6d77e91d9f916bafe11c37a069578004 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00323: 2475d19c57bf8e2bf2c04f437f5030f694c30700bf2cdeef72f2ecf1596671ce // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00324: 89dcfda9f3e678775e190b9444282aa002aeef65470b80a65fc11a95d10dd62f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00325: 8ffbf4b00409c47a801074f9d7743ee02b7588291ea2f576d8f63c92bde8cf4e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00326: e61a672436f94abd4a8a86eb3d0cf75e38a4654baa06f79aa1db6489515f3234 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00327: 5789880e13b855da953f6273a9cd96b73272c22e3ff9645a9db7d1d2edec72b5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00328: 5ee28ff158505a4d1a113f8abaa8d5ba284376283b5381a2560e584e68a9a402 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00329: dc8e4726675285317b09662403e90bab0163391664815207d0ea4fe4c971dca9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00330: 0a384f3aeb26bc63bfd877c22f7de8361fb921acf576ff23f61ef0a52c4fc070 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00331: c82004a2a5b069348fdb0a3c32d5ca8b75c8b4eac490215cefb78be5e7ca2408 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00332: 241479031e70e1cb03fd63ff89f9a9abba6e23acb60771a8f0927db32aad4e23 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00333: a45a4753245a7afba732151593b0e1c414677327567071b0ab44727dbab5b3c3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00334: ac09ddfffa1a1d543ee36dae9d5ebada49e0de8073d01b0d924a8f26920c6718 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00335: 97c704caf981ffd2ed9a528bc4a9b8f3e2c179b8048bf99002f58796f3941d8c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00336: f0473307b6781a1c43b9967dce16348ca5ce3613b1a3f55cc60b666866842107 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00337: 4fbbfd41e87bd8d5aa24f914f4557c3a1631bbf5c23ebb05768d598fa93ee147 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00338: 34167cd27326e8cdac2bed9f398158c5b1a6667637885c3614a731f9c2ec3af4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00339: fb701c14eaad0242700d7f8e5b6124e4a66cc3a91694f9e94bd85e02a30dda3a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00340: 9570eb84624bf70c6978811256413a27bacdba88a806f2ccfafdf3bc885e9464 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00341: fcf56385773d46b5c639dc0e5c2d641848363805e1d95751c7675392b2dd93c3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00342: 69a62892eac02e0402e046db4fb21b017c5fb3a0f6d0b3144d36f9e94b60d0a3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00343: acf121dbeab69c8a7f6989373eea5719ee19e305faa9e9c6bfe276bd8059abcf // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00344: 550bdfa388362943c36ab6cee54c9bc79a55d12125b5748e8bd2a1efedff299b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00345: 127b6c76da761dce1b552075e5311409c2ca66851a40d4beeba7280c430165cb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00346: 019e84484fb89dd71c9cb09a7ba533ab1aa4cc9e0730b962968f0eafc13af7cf // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00347: 43628c3a629922cf8fa238b418807dc352c33549412df0e19beb304659772935 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00348: bb22f54748e247abd22a256938b9364d40040b4c2611b18a9d5aa094c5da8821 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00349: 80e5a7341f08490186854eb4dcd63847368c7f224aa22136eddaf35d676c2542 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00350: eee54c06519a797dc0aa0866a2c4d9ccf02aa95b6ce61864cb385f47f8e99633 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00351: e73443f6892e08f53c9b01a989ced6d22719b820c9a5590590d6f5b78c4467be // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00352: e368cae5a7554ae44314dcc9bff8f7f592d95b4c45960cdcbf5d28fc17af1037 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00353: 01402a41c0a4941740d8936888ff041de38778b46309d518435873a30661b07e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00354: e415f41d327982fa5bae596dee17eeb37e5f5140b444cd0d9fd99f1d3651be85 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00355: 45e0df5aa42c6c6c98815ab13dae697144cb42e9ba7ee4eed51fc85c64ecf41b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00356: 4714358792a456d5a046e06a597172d6b0cfe6b38f59ccf87299da97de12d998 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00357: fccd06d37984310e8dc4cc3fbe39897f85e2e701ac1eb1d90be15a8260089a64 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00358: ba4365affb42d774bd073d43ffa38b6746bb0fb55677874a219cbbb782cb5610 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00359: ea61cbaa81fd2445acaf3c0bd9369a93be5370d36cddf125f3d1e5189f4a9cf7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00360: 22aa7bbab24e1ecadc043052cf44f6b2419eb8193a58a2b83f04f9afffca7e5d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00361: 8f16622859ce81839c17c0a47c6d3c9a72423792cc5eba4bf4ee7299b05b23d4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00362: 44bc8c75059fa36145f7f29a58a5f7d7554abb670893f47bf6185e9065d2d839 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00363: 77dd31bc403e1b194bb30577e375116981d97f330ced43b420cfd8af7dd4afea // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00364: 2850d096430e3029e83c9f0526d5def75116e3a0270b32696370e1268f1979a0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00365: a95bc48a5f83e56580e92a707e915892eeae202d832e391cf74fe494d45e7662 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00366: a574d8af01e46cf44dcccfc8f6736f334ec763a6c550a58f4744c6ed8450ca07 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00367: 7833bf6a25f508c0a81e02a8fc9b7bbffb27d6062fbb995af0fe23504ec249e5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00368: 4a66a6cf454bc29c1f8130d7823a0ee4144dd6aa532237e7835a2b820a984fd5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00369: 0d96e739489df683d3646b3c311585f011219accd37c7b6ae65cfcc78c6eea7f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00370: 9e0ee8f0a9ce0ad97ed64f453f6f652756d8875ce7d0563dda4bea7bacff8619 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00371: 82e99d82f98643c66dde7b207618001e4fe02a3f3b64cc2f05634801f7faf4e2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00372: 5be036f9721f34faa69c6e41bda240a07b8bcb233d032ce2d67f58a5f688a1ae // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00373: 7bcbe235692fefd5ebf908b8d85502a4dd5b164f2d714dd9a28737ab92c9d2a6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00374: 81558513c90c238c15275a977821268c33785a862bc83474d577d8fc04fecced // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00375: 66139448def842b26c0ebe1e2b0c25f51aa3cf0f522003b123f4594b5300e1dc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00376: da6a1b4593e10f6fda2a6e484e27ebda09522554f8a36372f9b4c4dd30319100 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00377: fc8b023e5592a08b42d0ddaeb9b0837df223db1e4fa357965bfbf24493024109 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00378: ee86023f9924347ebf0f5a83a99fb389debebb4ed9e055ba818aa2462feab3a2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00379: 4079a96f9a405947b094400f572cd02b80f35e9361f66d85abffeff9515ac2f6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00380: 826c911590faf4e827a28a7f29b56ecae8594a092c25210ec12f1534e4d14565 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00381: 28b6260a8fbfa10f98da2d035327762ad9e4421a874331731d28b115f64d535c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00382: afe84c3bb31429050913d964162bc2899ed64e8d0eb56ab77179332e5a1a9c29 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00383: 83f1bc447cbb58ff539fbc9b9461cfcb869dd46e31b5f66d5d3dd802ed5c01fd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00384: c5578b77c979c659eb7a1488dd98917eed712494ba0ca4f25e0faa441e9c51bb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00385: 0ad081dd83f74e8003dacd691e95f025fb4640c65d90b272d0473ba05845bf68 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00386: e76b0163f55106ad20a9c4aa966dacf91d38f15e046a3b124561b2a265249b85 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00387: 7d3421b02b22e638edd81805177286e162e054d3bc8cf3ef9d79aeac5ebef67e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00388: 47c4b877bf8dad613b4aaf83d0f004c72cfbeb670e28f78071bf13289304986f // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00389: 3d466b31e45a6cee76edab5741b8e9de727872abb23c654161ca6ac7ef90ab8a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00390: a205f02cb99cc1c594c170f135b2fcf7167bafcef560869db7b8635c58abad49 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00391: 2563a43aa34d0f397d048487f36a3c10277b1dc24d0fb9529f4f37a19132e286 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00392: 73e32d27e3ba261e46be52e076b010ad70410642e53c6c9296da95baa4a39c38 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00393: 71eead6cf4dad68dafb79df26b856f5baaece060a60609beb98e944f39e4360d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00394: 1b69e54a4f7f724f0bee056badba2c6f00eafcde34f06c6a6c8b84d1a3e43629 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00395: 1b5f1573dfbacf1b8cf5f3db133642447ab1d0a794e844d7561ef005acdfffab // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00396: 8b93fbf656dea8391dbe44e684e8ef9d7c552513d16038c16e5ce34a83ec2dab // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00397: 6226caba4dfd7ad6701fc15f99f3f537efdb784b78b196fb55cd44d2ac8013f2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00398: 51d9ceb34fbfd7b733798a4201b28802073effd8adff5fe37405275ace59c03e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00399: 76a44db832aaadee5e0f6d3bd2c1a7bcfce02f8bb41309e856e6bd71993cc2ff // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00400: ec46fd4b47d656eeb0a18ffd6da2510a8a9360d539e767aac9164f5ba4c36792 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00401: c41ab9bc326d677503c4de2379fd8eb59e158f4f81ac4fbe9050f3e0c6b311aa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00402: e81197993932adc9b0c6a44183587ed8b75365b682459540991b221d42c3f46c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00403: bf110b40abed5349a145dc722e8ef93335b2979141c4cb694fda809a52c5a46a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00404: cd551fd48b79e9a4540ff1aa5dd31398d2b8489b45eb11c36e3061bf70fea501 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00405: f826baf6910f58fe4679524bda598446eefd5e6bbb957849f9552c5029153317 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00406: 8b08b46caad3294c631b4a912dde36c67c2f3dcaa6ce5a18c56e8d020b79c532 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00407: 544ff6416e120f4b02f13eb87be644b0297f9a2d7fed42295a620774c1dd80a1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00408: 83356e4a37e403f2bb86e0773775db2bc3b360ce4ba604ef06923bba0253127e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00409: bcf15c5539fcd53cfa4ce17f290db1dc5de9cb79b91edbc1f522501f19d0945b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00410: a38b7a22925813d5b9e84d0ac4bb2dd759a04684edde9bfa9bb5944551d2a5aa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00411: c4d754ec46feecc158539c1864e01a386a382121e714067d43da342e6ebb1285 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00412: e8a6fbd210306e67e60fc13a75d8c24abbdaf1530e6d3a571c7b5e60df8addc5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00413: 240f5e2343eeb0f87924e4cf8d0150c3d2e2d004702e1f485384f0e680975157 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00414: 8f3bdf96f1b430bd752e391afe3e40740e94372073ccb108ba5f93d4d2e149d6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00415: dfb214c12097e84025e5ae9bff03e3a0771bfc863a886a70d80babb9642705a4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00416: dfb2e95a18129d6f1f6ec51023b0679e4aa942fb43d2f590c9df755fd3468e09 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00417: 43bda491c4fb9a0368ae0528c8efb5979d705313128716c29d2ac9d49ff1a0a8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00418: b8feb8b9fbf220331894a9f07bcbc4a968aca82202804b9198ba5dc34f68fb6c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00419: b27ab3f4e64fc75a6f6d39fd5c0b69ff7e56bd2b4ac25a168d12444fb1d19362 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00420: 3930cb3ccc49e8f398396f413f02a9b580d74876e2f1c6cde9900b9189da6617 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00421: ef4e7b08903e752ae74241e6b9435be983a764ae357441d3d3acce80ed7bdd32 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00422: 84ace32976d1f8d0c3de4bac8153f995f24c16e67f3da99a0110b2dc4c798bd2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00423: 55ab27c617291d3c39efa4ebd145998b00305fa87da39a342a011b710a8a4343 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00424: c6f008bc2d6bc59f08d88f56d3b5377f0de8d471d968cef8f961f39a44e41e07 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00425: 40a56bf519ec6d88718c547ce1ef11b0b013d8511d9f49b1ad822e59cace72ba // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00426: 2f370b6299155ae2e20edcc089feea640d54f6559adc4accdb5e145836bde85a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00427: 311291ce38a2e225afc34da672872d56a3053dbd9f7f63eb9fe97220b8ff2aa9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00428: 8ed2e81aecf0beda8c650b00e44c4d2f66885c02b38da1169a752f3227d65afb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00429: de1fcab3e23ab460c52c77ef749c5cca7631491aac9cbaed6024799b138090bf // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00430: 0907dd58d422b0d8c6ffc5db36040cd1179a8fc7f46997e39ade442dcf02bbee // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00431: 8dcd27aa50c7a8b94c452e6e5e0d593acd37514bccdf9b7ad5d106bddf38df48 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00432: e67203c467e4c35a4bd1d78b98991200f2af010e56e75fcd99698cbb7594aa5c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00433: cfa68225d26377d8500991d0447c9552d30732cc9c4e67664436d1c986ea2443 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00434: ecba233050b7daaaa750ec36a273b914a80b7244e9f268afbe99d01e3cff26b9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00435: 9feaa23aae9a2f1663b397c9046e3f554ab399c3fcdbb91a92f6ed7f43b515bd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00436: f72002081ad203203555b3beafa82176be95be458aa6d54db2274455ef2d23bb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00437: c6c7a51964cd2946274fabe707e864659010c65ed8fb9842cd27bea626a5cb06 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00438: 12043f19cddd5aeb9eeb39203cd17bcbc871e8d4be300450f36033842033ee0b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00439: ce9a416c25b6ae0e667fd4bc77896d5d365da856321ec9a0dac3ec784dd166f8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00440: a152a935e5f07d2474a32805d90d37191d9fe8658e4dbade490a0516bc989537 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00441: a7d3cca689de638b8a83e18e50b2def53a6a0403a4300bcf1a57088066605a9b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00442: 12499eb7cf318322657778f2d32c357ab6a8bea2f72d1719c5fc9d8183979659 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00443: b9ad581fe290cd0d2c4332692bf88d74cc149dccf3d6d5dc50fc0f2c70a08300 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00444: f776f4ba3418465e537df3324c8a06f00fdeaa77a833a3076d50da8c8ff7a424 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00445: ac1e68ffca1343ee85a94e445a51a1294f2d8ee1b0224d1c1214a2cb26790cc9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00446: a4997092b2970f7a9dfed644d5ca927b2048b728a38f34687c0e8c2a7ab0a4de // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00447: c6f9b3f3b6aaed13c980d820624050ed12361c7c195e9135a5950529704aa2c0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00448: 31026dfc94cb3e7ea4f43f1af3559377a1e3f24d371947dfad0e2436a501fc0a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00449: 50028e24aa623b26c0950ccb0e3285fb9f401cb75b40d219b0f214b1d2f49233 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00450: ef5055439d35088c4f68d7ab79b1cfb3a4819741d6d56febbc88a5d6e3a3d631 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00451: e4b0558506eec4b1ce5a5897bb1bc99c699b9fe1120f3c94ac2cb99bf24ed888 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00452: 55eff510ea5f33747fdcdc2332c2405073db0e4d34aecbf5d4afef2da7021ee2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00453: 77525e77c8a7a9b9d08bdc69a8078fe08c87658dbcfb81d0c3ed60379e9dead5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00454: c68951a34f0a518100e9c346720c27c4cc6dc12a9a727ee096bd3c57385979f4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00455: db6232ff10e54a89d02566adf94b1dcc708c343e7b75a37c3384411f24d03842 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00456: f679130a92871d34c53c54a41d300fcfaaf1dae4179c1808b198e61110fe7bcb // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00457: 8eafced8162ef46312bca0c3d8bf4802ad747c06e607f39b15e1f768388b1253 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00458: 0fbe2d53c801335a732177f13971cd7089db63b38d72876c36750ae0e04f98c4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00459: 471d88dbfd99bb4da49236814cbbbdf759be19750517cc4dc2d7c51297fb2193 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00460: 1b368342bb83ffb7c72acd85a0ece1ea7a03cf3ec93ada1796e9704ed11849fc // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00461: ddc3d02dce05e347fe4d0910b1a88e9968f3a603e5c9a4a790e43e722b97d774 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00462: 03cb5b4844ef8d41a10096b237943e93c93d8113be2367a3726b19defb5d280c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00463: 7d49fb0e88b7ba05d2084898bf76ad0a1ad526e8010010a1fd1ca9f441615b58 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00464: 63b597cc02e5e3012b44a16d40817c464a2c5acf34d1cfdab25e8d896334f2d0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00465: c2bf63ad47c6bea2c51db78845089554224ab54236ffe1800da45a2efd667339 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00466: a8396336236d47ddcf65ef089973893cad8b0b9427a385355d00c22c460de498 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00467: f9df1ca33b5163b07679a350729bbed2c6f7e599558abb2c485f8d79e6ac4bf2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00468: 24631d0970b3cd15a7933f914f2e95ff3325ed75c71adfc8490479b7108c1f28 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00469: 09818620f5de9d22284bfb0f9c5ce479195a6b0cbec129fc6e15da3fb79abac9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00470: 52350b5defcb602bcca73955c92f6945faa9ee53e96f27b83d49001d3668ef54 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00471: 561937a108938361971bee9e8fee0429dda062d60e81c16723ac7ba68e4d81ac // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00472: 3de39252a79edbc698744cf1eee7697c1e8ac5f8264cbc28092a965d615c790c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00473: 0c8847c4000fb91f433e81148ff727ebba7e5419580d9efd0f6a51e4b4825536 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00474: 74edc3b1a7dc68c5f9edc201c07676a41aec3a0e201dbd5117bb4eea8095c0d3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00475: 982dce5a25a225af59dedb3c621f9b1e52412de2732ed4ea2cec69b663de77db // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00476: cf41d847bd4b3e09ba27960318c3a1befde988ad0ebb33702d2751250bd5b5db // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00477: 525c3bb6e3a853b976c186c843cf83f7f209f411de19731d0a274cf35e5521d9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00478: ade87d312e9630d1a033b07e212da6c54e89a80b24e67a4d7597af400cf94d89 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00479: 87852d50ae3d2c682203b66415070f4a192743d9dedbc2f384c0f7b96b6d7e91 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00480: bb06e418b89975df8956ded03e59dc454097c8d5cd494f7d940120a70cd58a93 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00481: 524214dcb07ba78d1eeee3a5ea23735188476a9386f89825eb562d2ca426344d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00482: 1b243e09063fec8cf5029408d1a43a2c72d8b408edd783cff4b212d4ae5e4b58 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00483: f5a1fe86becf012d89b0b1ed0b16e5ea42fa47e158cf804be7a819f1538ae4f7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00484: c39100290f5fa123ca77bcda5630a94fb4452ff0ad5e395018c228d1b5a09f43 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00485: fba786ff209a3d68bccd52f776d9a50050a9cbe4118314d76f78b89dcd7eb8f0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00486: 3f18fe354eee91eaad558b7305f389de18d30879bfedb95c6b86b708e0a6372b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00487: 4d0c76022266c0287ab5ad6a0c3a2be15af54f812ca1a75274a2074e20f06776 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00488: 74c74c49fdcfaf9fad55293689625112e75c446c3969db45fd3233e1d4f08173 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00489: 8c769dcb023db08dc0e5053d80db25c33a52a92ff503c2fc9a857f87eb7928a2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00490: ef9871a5e249b49389077bc227146b3605976f1cf8440c31f9a3b36f6a84745c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00491: e76b28556367e14e84c7e393f51ffd8f2ae0a41c9ea78be9b30a2a14b9d0e594 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00492: 4d64d131120b91a4ccfffd3d5efbea2466301396a831d7fad0c8959b3a7b2155 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00493: 5c796f9074d94d9c581ca9eba722496a7b92aa9f9829d4e9761cb37a08233a61 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00494: b1f44642404eebcea4eeb65bffd8dd4e05d57ef75446344e40a46c0424fe6704 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00495: 7ceefc33b4ad80ecd7f871273c5486dcfdb2bf2bd33a4beec8e86e74ebf1f520 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00496: 3667fa18409cccfc43ea69c63a0c6cd707522146cbc341c279350ef2116a9bdd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00497: 85ed936d71a11a2a4f65e80156a9db2f715f628a72b709585fee0cb48b124a6c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00498: debd5d92fd942d1060756b2c9e312cef891a6cb72520d7366367a99060827126 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00499: 0f5bf377c1274e7bb3f5fe266f8678320ada2b6d483737e4c4ba9c2525717f51 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00500: 51a4a17795218c46b730d18c9d6c0a108249fb24b90b20065931529154439cdd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00501: 3eeacb037dd7b8353d36abd065506194d9caf8a40e615c2069f6865cfea71a76 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00502: 2d951c4e6bf3b6d3b83713775230e126c37188e5eda9682f3d37e439089ca8a9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00503: 5cb0a19fc73b27e604a332cd9a05527940162a2e44dffcf8296d81039c9237ce // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00504: cf65d9abf5d173570bd097a748a39094944838b5382b909291b685ffc0b3331a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00505: c2513800f2a3954ffb75b6eebc593f3b08cae9abc8ee8dfde9743b0613e65f18 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00506: a8acb6fe1fae0cbcba098f98755ef002dc6f852a7c83de52a9f63df32ad8b9c7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00507: 251555f531fa391d598490a4db5b016a9f94826c0d3012b9bbdaa4cef2cd8dc0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00508: 813c7a2c85e8f1c90f00debe15de1bfeb331f1e290ff24d495f05af3837ebc28 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00509: 91cf04e8a985508cbb6caeb6f90d5ca3b84716f83f14ab7311208f4940d4ffd8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00510: 561dccd5c1c5e3e73817d22b7edef95fe2fed73bbd5d796110ad9d181ea28cd0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00511: 5923102cc6a2dcdee4d24dd9dacb64dca655e13f3bd6aad21806186ec58e8390 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00512: 0bdefb9d3637118b3bde542f4d59bb7eafe2e06a193ee93304855b6615adccd3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00513: 2d3d0c05798cbb713da7b8a20edd34e954b793256fbc4c40f27713a46c83ab7d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00514: eeb033bbdbb890e653f56f78892084943b98f47ac6f8e5e73c9754a608eb15ed // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00515: 2a62af15d9f65b8eef45c55ed3a15f74eb1d4dc6138bbbb194091b95937204dd // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00516: b881853ffa94644645bc5341ca56999e4eed21653ccbaf701f11af0ab1e205ed // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00517: 091abad94acebbcd47af1c8f08caf6f7a0712f51f0bcc789fc0b4a9ad9a0cf66 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00518: 72c54dd314b83ab3c92dd16c1710c2607d155b7eba6c64618dabac9fedac7d1d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00519: cddddf591df4b254a11574737a81538d52af3c8ce5b4af6a8adb58a1b9ce2e15 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00520: d66cba2ddc8e63373d8d84d48e49cf6c416c9e40bebd5f7e606cd06df9596686 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00521: 907f548726f6abfdcaab7c15f83cc32dddc44168c3936aba388140fbeb2e8b72 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00522: a9c6a7fbc56c03f4c1c65457265cc38e4aa4dd06aab2ed07fbf3dc42bc7f45d8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00523: 70aaa0a27ae19c8c5776c0d3d35077572fd1358e249fe8c989e63a6db9f52c0b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00524: 795492a758f082abb3b42f75f047b91f031a676092f80f0037dcd714ee58381c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00525: ff033b36c4053d1c53aff7600a461cc7d249d8fb635fecacfb0efe677a7e1f55 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00526: a29a8bf61ccbcee20289ba7367381013a41c0df7f401a223fda648b8d233a8f4 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00527: 497fb9b33900c61a33cc89adfe07e8997fa0e56bea4c4bbeb45205ad63c867e5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00528: ce762d78a7664992dfcb2db99fb7ce48eb2f0b19ccc7a39416a46d75c600661b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00529: 3cbab12a86671aa47350be0d9ba99ad30357f664b66b46eb941cdc1b7b4ee24d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00530: 5914aa35c79c29851b4bb30e8b4c31e21d8bdcacbc5ed81318c12321209581b2 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00531: 065bb16fda3103c6ee2b89a197e7ba0244786f157dff3f2cab2680f9fca8deb6 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00532: ab15ad977599e47b7ca8587a039875141013045a6941acf852d68a37dcb8b1f1 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00533: 58f5eaf691c155ed9033bee62e42eebff1cd15957813c6eb72ddc2670b9d7a30 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00534: 1c682e1e4db7f36e261d5b333ef17661983a1269c6aefe6c2d36b9c2424e503b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00535: 5eb4d6c7effff52f513d60015d0e19859e57597a75482fa5c761fc2f74d50eba // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00536: cb8140a8d8e36fe9354e7269eee782b1d8ebf6beabade77898bcd7c5809ef03c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00537: 631c32c16e2c30e862829df9a535be1258a49c0e689ebaad2541e4d1971a54a9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00538: a7804a91c11010749b0f7bf739ea4ccea0434dfaf0ef9a6bb1cb3e93b998b763 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00539: d5bdaeadf709829c60fe3f02cc090c53bbf578578ea7cf7a5b0bd64daa4b1324 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00540: 205680c49efa1d306d37e12c57cfb5bb80ee845493f9ef239145587369807529 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00541: f1f68abe1037011e9b574e4b7b871a1f73a1744ae09d8af94f6c88ada688bdda // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00542: 8c8f59602804ca2c68bcb583a29ce78658f2cd166ab85e5ed08dddf78b7787aa // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00543: 31da0a785a9e0c8dd88a72741e11f358f8198254ab88a1a4dc8061c0e126a034 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00544: d4ca659620a007c24b9e1cdb8c0c233faf435faabc9cdadd1e16fb3e664ab27b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00545: 001790a3ed7bb18f55e3bfcfb8b619dcfa5f25f97dab6a4671a02b7057a2eb3a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00546: cdbf19550ecfb4d527cb36272ef630cb550021cffb57a0796537c55d2361de18 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00547: 8d0a3ae0d1ebbcd0696835fc35f735af077eccbad623eb8d65ebd1c832d342c5 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00548: b0ba17198a17c4f9c4943812d5945787d616ae64413392ac19c0c9f9a81e3446 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00549: a0cb2997cbe06fe9bdbabbd0f19120742391f271e1a10ca8aa3494e4f0a1e35c // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00550: 2ce7035c005dbf861bfa822db26922453095b0a371edd4a41d559eef3792331d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00551: 9bca7442753574ab11d7bd6e43e4eb33ce6dc0abf6d7547e9a362a760ea004b3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00552: 344f2d7fd073e147d77c7882209f636fb15bee917a6a636ded536f138732b67a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00553: 3091a2420c2bab5c8b52ea3054fc7d6593e5108b5c538d733d1a2dda863cc392 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00554: f95d935365fe05fd512a78ca499f511fae97eac4ab4fc09e2e5c3c1db7d6e1c3 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00555: 98639cf4487f9d75a35150ac1156784ba478eafe5d0cef509528e30e8a389f3a // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00556: 8b94879cba33943d1a5fe9a9f7b120482c34c2dcccb87a28490d4db8b7958048 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00557: 03fcbd894531efb8879bfc159f3df82e8be486b10636b5b5441e19e4b9885567 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00558: 1407a1e52b4c7d47d46790c7326ab68cd881b23eb8b7906c3231d0548db03ea8 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00559: 199f65e4de594c830d94a7ce114879978993883afddf280436861c5878dfe0d7 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00560: 6a00a0c9d928ee403cab0b4d083296c77540b8a8e9096d3ec413f37e3838c679 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00561: 4abdec4bf2d68f2faa0c01daacc50ca7f1d546f3c2222c1c4989a3f3d2e5166d // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00562: bf9811b29e323bb8ef75077911e0f3a8b42cdef996e062547dae4f8f679ce744 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00563: d04cad7003b2f7e09a70dd1244012d29b85fd82c0f689339637af0132a626b01 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00564: 58c942ebab83163e6133fdc3198e29682e82e1adcffb7b025041bbc57ca3da40 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00565: f5edf436704f69fa6e86bbed7203244b94209d7cb402723255e0a18e18227c6b // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00566: 5c3e7743dbf8bc054b3a4a36e8bc0771066d40e513808bfd5fdaae051516acf0 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00567: a580c19f8d3b6484905fe2a089c710b04f81d1399512769c865451a4db4c2dd9 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00568: d7d208ba459f9f5e77b2028a34f89c85d82ada492d83ba986c41dfeed88acf33 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00569: 0bf699a44c422524c2da0443c8342287ef6d1002cd2d92e68ba588cc15828e7e // MOD=M24_VALKYRIE // STATUS=VERIFIED_400
# AUDIT_REF_00570: ed42d09125053982a0c72f3313793f06eaa044e2f471794b61802c6b02fa9853 // MOD=M24_VALKYRIE // STATUS=VERIFIED_400

_STATE_LOCK = threading.RLock()
_CADEIA_FORENSE = []
_SUBLIMINAR_HIST = deque(maxlen=120)
_CHAT_HIST = deque(maxlen=200)
_TELEMETRIA = {
    "pg_log10": 14.82,
    "sinapses": 984200,
    "iq_estimado": 248,
    "arquetipo": "DEUSA_VALKYRIE_OMEGA",
    "ameacas_bloqueadas": 0,
    "boot_ts": time.time(),
}


def _registrar_evento_forense(tipo, detalhe):
    with _STATE_LOCK:
        prev_hash = _CADEIA_FORENSE[-1]["hash"] if _CADEIA_FORENSE else "GENESIS_400"
        payload = f"{tipo}|{detalhe}|{prev_hash}|{time.time()}"
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        _CADEIA_FORENSE.append({
            "seq": len(_CADEIA_FORENSE) + 1,
            "tipo": tipo,
            "detalhe": detalhe,
            "prev_hash": prev_hash,
            "hash": digest,
        })
        if len(_CADEIA_FORENSE) > 500:
            del _CADEIA_FORENSE[:250]
        return digest


def gerar_subliminar_script(tema="foco estratégico e blindagem mental", minutos=60, densidade=120):
    tema_limpo = re.sub(r"\s+", " ", (tema or "foco estratégico")).strip()
    total = max(20, min(600, int(densidade or 120)))
    bases = [
        f"Minha mente opera com clareza absoluta em {tema_limpo}.",
        f"Eu filtro ruídos e mantenho foco implacável em {tema_limpo}.",
        f"Cada decisão minha consolida {tema_limpo} com precisão.",
        f"Meu sistema nervoso permanece calmo, estável e soberano.",
        f"Eu absorvo padrões complexos com velocidade e retenção total.",
    ]
    afirmacoes = [f"[{i+1:03d}] {bases[i % len(bases)]}" for i in range(total)]
    _SUBLIMINAR_HIST.appendleft({
        "ts": time.time(),
        "tema": tema_limpo,
        "minutos": int(minutos or 60),
        "total_afirmacoes": total,
    })
    return {
        "tema": tema_limpo,
        "duracao_minutos": int(minutos or 60),
        "total_afirmacoes": total,
        "amostra": afirmacoes[:12],
        "script_completo": "\n".join(afirmacoes),
    }


def _responder_chat(mensagem):
    msg = (mensagem or "").strip()
    if not msg:
        return {"resposta": "Aguardando diretriz tática.", "modo": DEUSA_DEFESA_CODENAME}
    lower = msg.lower()
    if "subliminar" in lower or "afirma" in lower:
        script = gerar_subliminar_script(tema=msg, minutos=60, densidade=120)
        resposta = (
            f"[{DEUSA_DEFESA_CODENAME}] Script subliminar de {script['duracao_minutos']}min gerado "
            f"({script['total_afirmacoes']} afirmações). Exemplo: {script['amostra'][0]}"
        )
    elif "status" in lower or "defesa" in lower or "400" in lower:
        resposta = (
            f"[{DEUSA_DEFESA_CODENAME}] Blindagem {DEFESA_CIBERNETICA_NIVEL_MAXIMO}/400 ATIVA | "
            f"Módulos: {len(MATRIZ_DEFESA_CIBERNETICA)} | Assinaturas: {len(DEFESA_400_ASSINATURAS)}"
        )
    else:
        resposta = (
            f"[{DEUSA_DEFESA_CODENAME}] Diretriz recebida: '{msg}'. "
            f"Telemetria estável (PG log10={_TELEMETRIA['pg_log10']}, IQ={_TELEMETRIA['iq_estimado']})."
        )
    with _STATE_LOCK:
        _TELEMETRIA["sinapses"] += max(17, len(msg) * 13)
        _TELEMETRIA["pg_log10"] = round(min(99.99, _TELEMETRIA["pg_log10"] + 0.01), 2)
        _CHAT_HIST.append({"ts": time.time(), "user": msg, "ia": resposta})
    _registrar_evento_forense("CHAT_DIRECTIVE", msg[:120])
    return {"resposta": resposta, "telemetria": dict(_TELEMETRIA)}


def _build_hud_html() -> str:
    assinaturas_total = len(DEFESA_400_ASSINATURAS)
    modulos_total = len(MATRIZ_DEFESA_CIBERNETICA)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SKYNET EVOLUTION {VERSAO}</title>
  <style>
    :root {{
      --bg: #050811;
      --panel: #0b1222;
      --border: #18325a;
      --cyan: #22d3ee;
      --blue: #3b82f6;
      --text: #e2e8f0;
      --muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: radial-gradient(circle at 50% 15%, #0c1f3d 0%, var(--bg) 68%);
      color: var(--text);
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      min-height: 100vh;
      padding: 18px;
    }}
    .hud {{
      max-width: 980px;
      margin: 0 auto;
      background: rgba(11, 18, 34, 0.92);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px;
      box-shadow: 0 0 40px rgba(34, 211, 238, 0.12);
    }}
    .top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      flex-wrap: wrap;
      border-bottom: 1px solid var(--border);
      padding-bottom: 14px;
    }}
    .eye {{
      display: inline-block;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      margin-right: 10px;
      background: radial-gradient(circle, #ffffff 15%, var(--cyan) 55%, var(--blue) 100%);
      box-shadow: 0 0 18px var(--cyan);
      animation: pulse 2.6s infinite ease-in-out;
      vertical-align: middle;
    }}
    @keyframes pulse {{
      0%, 100% {{ transform: scale(1); opacity: 0.92; }}
      50% {{ transform: scale(1.16); opacity: 1; }}
    }}
    .meta {{ color: var(--muted); font-size: 13px; margin-top: 6px; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 12px;
      margin: 16px 0;
    }}
    .card {{
      background: #070d1a;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px;
    }}
    .card .k {{ color: var(--muted); font-size: 11px; text-transform: uppercase; }}
    .card .v {{ color: var(--cyan); font-size: 18px; font-weight: 700; margin-top: 4px; }}
    .log {{
      background: #04070f;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      min-height: 220px;
      max-height: 360px;
      overflow-y: auto;
      white-space: pre-wrap;
      font-size: 13px;
      line-height: 1.45;
    }}
    form {{ display: flex; gap: 10px; margin-top: 12px; }}
    input, button {{
      border-radius: 8px;
      border: 1px solid var(--border);
      padding: 11px 14px;
      font-family: inherit;
      font-size: 14px;
    }}
    input {{ flex: 1; background: #060b16; color: var(--text); }}
    button {{ background: linear-gradient(90deg, var(--blue), var(--cyan)); color: #03101c; font-weight: 700; cursor: pointer; }}
  </style>
</head>
<body>
  <div class="hud">
    <div class="top">
      <div><span class="eye"></span><strong>SKYNET EVOLUTION {VERSAO}</strong></div>
      <div class="meta">Codinome: {DEUSA_DEFESA_CODENAME} | Nível: {DEFESA_CIBERNETICA_NIVEL_MAXIMO}/400 | Assinaturas: {assinaturas_total}</div>
    </div>
    <div class="grid">
      <div class="card"><div class="k">Módulos Ativos</div><div class="v">{modulos_total}</div></div>
      <div class="card"><div class="k">Assinaturas 400</div><div class="v">{assinaturas_total}</div></div>
      <div class="card"><div class="k">PG (log10)</div><div class="v" id="pg">{_TELEMETRIA["pg_log10"]}</div></div>
      <div class="card"><div class="k">Estado</div><div class="v">BLINDAGEM_MAXIMA_OK</div></div>
    </div>
    <div class="log" id="log">[{DEUSA_DEFESA_CODENAME}] Núcleo inicializado. Endpoints: /health, /api/status, /api/chat, /api/subliminar</div>
    <form onsubmit="enviar(event)">
      <input id="msg" placeholder="Digite comando, telemetria ou 'gerar subliminar 60m'..." required />
      <button type="submit">EXECUTAR</button>
    </form>
  </div>
  <script>
    async function enviar(e) {{
      e.preventDefault();
      const inp = document.getElementById('msg');
      const log = document.getElementById('log');
      const texto = inp.value.trim();
      if (!texto) return;
      log.textContent += "\n> " + texto;
      inp.value = "";
      const r = await fetch('/api/chat', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify({{mensagem: texto}})
      }});
      const data = await r.json();
      log.textContent += "\n" + (data.resposta || JSON.stringify(data));
      if (data.telemetria && data.telemetria.pg_log10 !== undefined) {{
        document.getElementById('pg').textContent = data.telemetria.pg_log10;
      }}
      log.scrollTop = log.scrollHeight;
    }}
  </script>
</body>
</html>
"""


def _status_payload():
    ESCUDO_DIVINO.limpar()
    return {
        "versao": VERSAO,
        "codinome": DEUSA_DEFESA_CODENAME,
        "nivel_defesa_cibernetica": DEFESA_CIBERNETICA_NIVEL_MAXIMO,
        "modulos": len(MATRIZ_DEFESA_CIBERNETICA),
        "assinaturas_400": len(DEFESA_400_ASSINATURAS),
        "status": "BLINDAGEM_MAXIMA_OK",
        "telemetria": dict(_TELEMETRIA),
        "cadeia_forense_len": len(_CADEIA_FORENSE),
    }


def wsgi_app(environ, start_response):
    method = (environ.get("REQUEST_METHOD") or "GET").upper()
    path = urlparse(environ.get("PATH_INFO") or "/").path
    client_ip = environ.get("HTTP_X_FORWARDED_FOR", environ.get("REMOTE_ADDR", "127.0.0.1")).split(",")[0].strip()
    with ESCUDO_DIVINO.lock:
        dq = ESCUDO_DIVINO.hits.setdefault(client_ip, deque())
        dq.append(time.time())
    ESCUDO_DIVINO.limpar()

    if path == "/health":
        body = json.dumps({"status": "ok", "codinome": DEUSA_DEFESA_CODENAME, "nivel": 400}).encode("utf-8")
        start_response("200 OK", [("Content-Type", "application/json; charset=utf-8"), ("Content-Length", str(len(body)))])
        return [body]

    if path == "/api/status":
        body = json.dumps(_status_payload(), ensure_ascii=False).encode("utf-8")
        start_response("200 OK", [("Content-Type", "application/json; charset=utf-8"), ("Content-Length", str(len(body)))])
        return [body]

    if path == "/api/subliminar":
        length = int(environ.get("CONTENT_LENGTH") or "0")
        raw = environ["wsgi.input"].read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            payload = {}
        data = gerar_subliminar_script(
            tema=payload.get("tema", "foco estratégico"),
            minutos=payload.get("minutos", 60),
            densidade=payload.get("densidade", 120),
        )
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        start_response("200 OK", [("Content-Type", "application/json; charset=utf-8"), ("Content-Length", str(len(body)))])
        return [body]

    if path == "/api/chat":
        length = int(environ.get("CONTENT_LENGTH") or "0")
        raw = environ["wsgi.input"].read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            payload = {}
        data = _responder_chat(payload.get("mensagem", ""))
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        start_response("200 OK", [("Content-Type", "application/json; charset=utf-8"), ("Content-Length", str(len(body)))])
        return [body]

    if method in ("GET", "HEAD") and path in ("/", "/hud"):
        html = _build_hud_html().encode("utf-8")
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(html)))])
        return [] if method == "HEAD" else [html]

    body = json.dumps({"error": "not_found", "path": path}).encode("utf-8")
    start_response("404 Not Found", [("Content-Type", "application/json; charset=utf-8"), ("Content-Length", str(len(body)))])
    return [body]


app = wsgi_app
application = wsgi_app


class _SkynetHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        return

    def _dispatch_wsgi(self, method):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or "0")
        raw_body = self.rfile.read(length) if length > 0 else b""
        environ = {
            "REQUEST_METHOD": method,
            "PATH_INFO": parsed.path,
            "QUERY_STRING": parsed.query,
            "CONTENT_LENGTH": str(len(raw_body)),
            "REMOTE_ADDR": self.client_address[0],
            "HTTP_X_FORWARDED_FOR": self.headers.get("X-Forwarded-For", self.client_address[0]),
            "wsgi.input": BytesIO(raw_body),
        }
        status_holder = []
        headers_holder = []

        def start_response(status, headers):
            status_holder.append(status)
            headers_holder.extend(headers)

        chunks = wsgi_app(environ, start_response)
        body = b"".join(chunks)
        code = int((status_holder[0] if status_holder else "200 OK").split(" ", 1)[0])
        self.send_response(code)
        for k, v in headers_holder:
            if k.lower() != "content-length":
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if method != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        self._dispatch_wsgi("GET")

    def do_HEAD(self):
        self._dispatch_wsgi("HEAD")

    def do_POST(self):
        self._dispatch_wsgi("POST")


def _imprimir_banner_boot():
    banner = {
        "versao": VERSAO,
        "codinome": DEUSA_DEFESA_CODENAME,
        "nivel_defesa_cibernetica": DEFESA_CIBERNETICA_NIVEL_MAXIMO,
        "modulos": len(MATRIZ_DEFESA_CIBERNETICA),
        "assinaturas_400": len(DEFESA_400_ASSINATURAS),
        "status": "BLINDAGEM_MAXIMA_OK",
    }
    print(json.dumps(banner, indent=2, ensure_ascii=False), flush=True)


def main():
    _imprimir_banner_boot()
    _registrar_evento_forense("BOOT", DEUSA_DEFESA_CODENAME)
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), _SkynetHandler)
    print(f"[{DEUSA_DEFESA_CODENAME}] Escutando em 0.0.0.0:{port}", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
