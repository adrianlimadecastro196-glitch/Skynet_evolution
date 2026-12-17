#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKYNET EVOLUTION v35.2 - NUCLEO TATICO GLOBAL (SEM BATMAN / SEM ARKHAM)
Gerado em arquivo unico Python puro (~700 KB) com:
  [1] Chat interativo + LLM opcional (muapi.ai / Anthropic) + fallback local
  [2] Gerador de codigos subliminares de 1 hora (60 min, binaural + espeak)
  [3] PG em log10 (sinapses, QI, parametros, energia) + arquetipos evolutivos
  [4] Giro rotatorio de olho azul (HUD /canvas / aneis / equalizer)
  [5] RE5, RE4, Terror, God of War + Xadrez Lichess conectado
  [6] Geopolitica (Brasil / EUA / Rede Global) + YouTube Data API v3
  [7] Saida no padrao Termux (cat > subliminal_... << SKYEOF)
"""

import array, hashlib, json, math, os, random, re, signal, shutil, socket, subprocess, sys, tempfile, threading, time, unicodedata, urllib.error, urllib.request, wave
from collections import Counter, OrderedDict, deque
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs, quote_plus

VERSAO = "35.2-CORE-CLEAN"
PORT = int(os.environ.get("PORT", "10000"))
DATA_DIR = os.environ.get("SKYNET_DATA_DIR", ".")
MEMORY_FILE = os.path.join(DATA_DIR, "memoria_skynet.json")
SECURITY_LOG_FILE = os.path.join(DATA_DIR, "seguranca_skynet.log")

MODOS = ("re4", "re5", "terror", "geral", "subliminal", "godofwar", "xadrez")
FAIXAS = {"delta": (100, 2), "theta": (110, 6), "alpha": (120, 10), "beta": (130, 16), "gamma": (140, 40)}

FRASES_BASE = [
    "Afirmacao 1: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 3: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 4: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 5: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 6: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 7: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 8: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 9: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 10: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 11: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 12: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 13: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 14: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 15: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 16: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 17: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 18: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 19: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 20: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 21: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 22: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 23: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 24: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 25: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 26: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 27: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 28: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 29: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 30: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 31: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 32: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 33: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 34: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 35: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 36: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 37: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 38: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 39: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 40: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 41: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 42: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 43: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 44: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 45: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 46: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 47: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 48: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 49: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 50: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 51: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 52: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 53: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 54: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 55: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 56: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 57: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 58: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 59: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 60: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 61: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 62: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 63: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 64: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 65: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 66: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 67: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 68: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 69: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 70: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 71: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 72: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 73: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 74: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 75: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 76: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 77: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 78: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 79: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 80: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 81: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 82: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 83: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 84: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 85: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 86: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 87: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 88: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 89: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 90: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 91: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 92: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 93: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 94: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 95: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 96: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 97: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 98: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 99: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 100: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 101: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 102: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 103: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 104: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 105: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 106: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 107: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 108: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 109: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 110: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 111: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 112: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 113: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 114: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 115: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 116: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 117: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 118: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 119: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 120: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 121: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 122: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 123: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 124: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 125: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 126: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 127: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 128: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 129: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 130: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 131: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 132: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 133: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 134: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 135: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 136: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 137: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 138: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 139: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 140: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 141: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 142: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 143: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 144: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 145: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 146: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 147: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 148: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 149: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 150: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 151: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 152: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 153: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 154: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 155: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 156: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 157: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 158: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 159: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 160: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 161: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 162: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 163: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 164: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 165: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 166: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 167: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 168: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 169: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 170: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 171: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 172: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 173: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 174: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 175: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 176: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 177: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 178: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 179: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 180: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 181: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 182: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 183: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 184: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 185: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 186: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 187: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 188: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 189: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 190: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 191: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 192: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 193: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 194: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 195: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 196: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 197: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 198: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 199: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 200: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 201: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 202: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 203: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 204: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 205: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 206: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 207: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 208: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 209: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 210: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 211: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 212: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 213: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 214: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 215: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 216: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 217: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 218: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 219: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 220: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 221: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 222: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 223: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 224: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 225: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 226: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 227: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 228: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 229: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 230: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 231: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 232: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 233: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 234: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 235: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 236: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 237: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 238: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 239: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 240: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 241: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 242: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 243: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 244: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 245: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 246: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 247: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 248: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 249: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 250: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 251: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 252: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 253: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 254: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 255: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 256: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 257: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 258: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 259: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 260: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 261: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 262: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 263: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 264: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 265: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 266: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 267: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 268: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 269: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 270: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 271: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 272: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 273: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 274: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 275: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 276: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 277: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 278: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 279: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 280: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 281: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 282: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 283: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 284: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 285: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 286: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 287: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 288: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 289: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 290: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 291: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 292: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 293: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 294: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 295: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 296: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 297: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 298: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 299: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 300: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 301: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 302: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 303: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 304: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 305: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 306: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 307: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 308: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 309: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 310: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 311: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 312: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 313: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 314: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 315: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 316: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 317: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 318: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 319: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 320: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 321: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 322: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 323: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 324: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 325: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 326: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 327: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 328: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 329: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 330: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 331: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 332: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 333: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 334: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 335: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 336: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 337: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 338: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 339: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 340: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 341: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 342: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 343: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 344: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 345: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 346: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 347: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 348: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 349: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 350: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 351: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 352: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 353: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 354: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 355: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 356: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 357: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 358: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 359: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 360: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 361: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 362: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 363: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 364: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 365: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 366: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 367: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 368: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 369: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 370: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 371: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 372: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 373: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 374: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 375: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 376: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 377: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 378: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 379: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 380: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 381: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 382: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 383: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 384: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 385: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 386: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 387: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 388: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 389: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 390: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 391: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 392: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 393: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 394: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 395: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 396: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 397: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 398: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 399: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 400: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 401: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 402: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 403: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 404: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 405: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 406: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 407: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 408: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 409: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 410: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 411: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 412: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 413: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 414: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 415: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 416: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 417: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 418: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 419: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 420: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 421: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 422: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 423: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 424: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 425: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 426: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 427: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 428: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 429: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 430: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 431: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 432: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 433: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 434: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 435: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 436: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 437: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 438: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 439: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 440: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 441: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 442: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 443: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 444: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 445: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 446: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 447: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 448: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 449: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 450: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 451: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 452: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 453: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 454: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 455: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 456: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 457: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 458: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 459: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 460: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 461: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 462: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 463: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 464: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 465: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 466: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 467: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 468: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 469: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 470: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 471: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 472: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 473: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 474: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 475: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 476: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 477: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 478: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 479: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 480: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 481: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 482: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 483: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 484: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 485: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 486: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 487: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 488: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 489: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 490: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 491: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 492: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 493: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 494: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 495: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 496: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 497: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 498: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 499: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 500: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 501: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 502: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 503: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 504: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 505: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 506: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 507: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 508: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 509: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 510: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 511: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 512: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 513: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 514: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 515: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 516: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 517: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 518: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 519: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 520: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 521: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 522: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 523: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 524: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 525: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 526: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 527: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 528: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 529: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 530: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 531: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 532: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 533: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 534: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 535: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 536: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 537: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 538: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 539: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 540: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 541: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 542: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 543: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 544: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 545: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 546: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 547: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 548: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 549: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 550: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 551: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 552: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 553: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 554: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 555: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 556: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 557: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 558: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 559: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 560: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 561: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 562: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 563: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 564: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 565: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 566: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 567: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 568: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 569: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 570: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 571: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 572: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 573: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 574: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 575: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 576: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 577: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 578: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 579: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 580: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 581: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 582: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 583: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 584: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 585: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 586: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 587: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 588: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 589: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 590: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 591: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 592: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 593: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 594: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 595: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 596: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 597: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 598: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 599: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 600: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 601: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 602: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 603: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 604: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 605: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 606: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 607: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 608: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 609: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 610: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 611: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 612: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 613: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 614: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 615: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 616: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 617: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 618: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 619: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 620: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 621: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 622: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 623: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 624: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 625: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 626: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 627: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 628: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 629: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 630: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 631: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 632: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 633: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 634: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 635: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 636: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 637: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 638: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 639: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 640: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 641: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 642: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 643: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 644: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 645: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 646: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 647: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 648: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 649: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 650: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 651: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 652: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 653: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 654: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 655: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 656: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 657: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 658: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 659: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 660: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 661: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 662: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 663: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 664: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 665: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 666: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 667: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 668: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 669: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 670: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 671: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 672: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 673: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 674: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 675: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 676: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 677: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 678: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 679: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 680: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 681: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 682: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 683: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 684: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 685: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 686: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 687: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 688: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 689: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 690: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 691: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 692: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 693: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 694: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 695: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 696: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 697: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 698: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 699: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 700: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 701: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 702: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 703: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 704: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 705: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 706: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 707: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 708: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 709: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 710: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 711: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 712: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 713: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 714: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 715: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 716: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 717: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 718: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 719: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 720: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 721: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 722: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 723: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 724: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 725: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 726: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 727: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 728: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 729: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 730: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 731: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 732: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 733: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 734: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 735: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 736: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 737: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 738: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 739: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 740: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 741: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 742: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 743: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 744: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 745: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 746: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 747: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 748: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 749: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 750: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 751: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 752: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 753: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 754: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 755: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 756: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 757: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 758: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 759: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 760: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 761: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 762: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 763: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 764: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 765: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 766: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 767: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 768: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 769: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 770: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 771: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 772: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 773: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 774: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 775: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 776: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 777: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 778: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 779: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 780: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 781: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 782: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 783: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 784: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 785: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 786: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 787: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 788: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 789: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 790: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 791: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 792: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 793: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 794: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 795: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 796: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 797: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 798: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 799: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 800: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 801: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 802: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 803: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 804: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 805: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 806: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 807: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 808: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 809: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 810: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 811: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 812: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 813: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 814: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 815: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 816: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 817: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 818: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 819: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 820: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 821: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 822: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 823: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 824: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 825: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 826: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 827: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 828: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 829: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 830: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 831: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 832: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 833: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 834: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 835: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 836: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 837: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 838: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 839: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 840: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 841: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 842: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 843: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 844: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 845: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 846: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 847: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 848: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 849: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 850: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 851: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 852: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 853: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 854: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 855: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 856: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 857: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 858: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 859: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 860: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 861: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 862: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 863: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 864: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 865: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 866: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 867: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 868: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 869: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 870: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 871: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 872: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 873: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 874: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 875: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 876: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 877: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 878: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 879: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 880: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 881: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 882: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 883: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 884: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 885: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 886: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 887: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 888: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 889: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 890: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 891: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 892: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 893: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 894: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 895: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 896: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 897: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 898: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 899: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 900: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 901: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 902: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 903: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 904: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 905: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 906: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 907: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 908: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 909: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 910: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 911: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 912: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 913: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 914: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 915: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 916: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 917: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 918: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 919: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 920: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 921: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 922: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 923: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 924: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 925: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 926: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 927: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 928: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 929: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 930: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 931: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 932: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 933: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 934: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 935: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 936: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 937: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 938: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 939: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 940: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 941: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 942: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 943: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 944: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 945: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 946: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 947: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 948: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 949: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 950: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 951: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 952: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 953: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 954: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 955: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 956: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 957: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 958: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 959: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 960: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 961: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 962: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 963: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 964: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 965: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 966: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 967: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 968: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 969: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 970: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 971: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 972: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 973: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 974: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 975: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 976: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 977: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 978: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 979: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 980: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 981: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 982: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 983: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 984: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 985: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 986: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 987: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 988: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 989: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 990: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 991: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 992: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 993: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 994: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 995: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 996: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 997: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 998: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 999: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1000: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1001: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1002: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1003: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1004: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1005: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1006: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1007: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1008: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1009: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1010: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1011: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1012: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1013: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1014: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1015: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1016: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1017: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1018: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1019: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1020: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1021: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1022: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1023: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1024: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1025: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1026: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1027: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1028: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1029: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1030: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1031: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1032: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1033: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1034: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1035: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1036: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1037: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1038: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1039: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1040: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1041: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1042: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1043: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1044: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1045: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1046: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1047: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1048: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1049: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1050: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1051: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1052: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1053: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1054: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1055: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1056: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1057: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1058: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1059: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1060: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1061: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1062: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1063: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1064: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1065: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1066: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1067: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1068: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1069: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1070: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1071: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1072: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1073: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1074: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1075: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1076: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1077: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1078: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1079: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1080: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1081: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1082: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1083: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1084: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1085: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1086: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1087: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1088: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1089: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1090: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1091: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1092: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1093: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1094: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1095: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1096: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1097: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1098: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1099: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1100: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1101: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1102: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1103: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1104: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1105: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1106: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1107: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1108: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1109: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1110: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1111: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1112: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1113: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1114: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1115: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1116: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1117: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1118: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1119: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1120: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1121: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1122: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1123: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1124: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1125: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1126: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1127: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1128: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1129: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1130: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1131: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1132: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1133: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1134: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1135: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1136: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1137: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1138: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1139: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1140: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1141: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1142: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1143: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1144: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1145: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1146: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1147: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1148: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1149: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1150: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1151: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1152: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1153: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1154: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1155: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1156: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1157: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1158: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1159: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1160: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1161: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1162: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1163: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1164: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1165: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1166: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1167: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1168: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1169: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1170: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1171: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1172: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1173: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1174: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1175: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1176: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1177: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1178: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1179: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1180: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1181: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1182: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1183: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1184: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1185: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1186: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1187: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1188: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1189: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1190: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1191: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1192: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1193: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1194: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1195: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1196: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1197: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1198: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1199: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1200: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1201: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1202: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1203: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1204: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1205: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1206: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1207: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1208: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1209: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1210: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1211: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1212: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1213: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1214: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1215: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1216: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1217: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1218: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1219: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1220: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1221: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1222: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1223: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1224: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1225: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1226: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1227: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1228: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1229: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1230: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1231: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1232: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1233: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1234: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1235: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1236: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1237: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1238: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1239: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1240: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1241: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1242: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1243: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1244: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1245: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1246: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1247: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1248: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1249: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1250: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1251: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1252: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1253: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1254: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1255: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1256: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1257: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1258: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1259: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1260: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1261: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1262: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1263: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1264: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1265: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1266: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1267: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1268: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1269: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1270: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1271: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1272: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1273: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1274: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1275: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1276: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1277: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1278: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1279: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1280: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1281: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1282: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1283: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1284: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1285: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1286: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1287: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1288: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1289: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1290: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1291: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1292: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1293: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1294: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1295: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1296: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1297: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1298: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1299: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1300: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1301: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1302: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1303: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1304: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1305: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1306: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1307: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1308: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1309: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1310: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1311: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1312: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1313: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1314: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1315: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1316: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1317: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1318: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1319: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1320: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1321: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1322: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1323: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1324: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1325: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1326: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1327: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1328: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1329: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1330: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1331: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1332: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1333: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1334: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1335: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1336: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1337: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1338: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1339: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1340: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1341: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1342: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1343: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1344: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1345: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1346: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1347: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1348: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1349: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1350: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1351: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1352: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1353: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1354: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1355: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1356: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1357: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1358: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1359: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1360: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1361: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1362: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1363: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1364: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1365: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1366: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1367: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1368: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1369: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1370: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1371: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1372: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1373: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1374: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1375: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1376: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1377: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1378: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1379: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1380: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1381: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1382: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1383: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1384: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1385: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1386: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1387: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1388: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1389: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1390: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1391: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1392: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1393: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1394: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1395: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1396: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1397: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1398: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1399: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1400: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1401: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1402: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1403: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1404: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1405: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1406: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1407: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1408: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1409: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1410: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1411: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1412: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1413: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1414: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1415: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1416: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1417: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1418: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1419: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1420: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1421: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1422: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1423: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1424: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1425: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1426: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1427: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1428: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1429: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1430: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1431: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1432: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1433: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1434: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1435: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1436: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1437: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1438: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1439: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1440: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1441: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1442: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1443: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1444: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1445: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1446: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1447: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1448: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1449: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1450: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1451: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1452: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1453: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1454: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1455: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1456: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1457: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1458: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1459: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1460: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1461: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1462: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1463: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1464: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1465: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1466: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1467: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1468: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1469: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1470: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1471: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1472: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1473: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1474: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1475: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1476: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1477: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1478: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1479: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1480: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1481: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1482: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1483: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1484: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1485: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1486: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1487: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1488: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1489: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1490: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1491: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1492: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1493: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1494: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1495: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1496: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1497: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1498: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1499: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1500: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1501: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1502: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1503: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1504: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1505: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1506: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1507: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1508: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1509: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1510: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1511: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1512: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1513: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1514: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1515: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1516: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1517: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1518: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1519: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1520: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1521: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1522: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1523: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1524: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1525: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1526: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1527: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1528: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1529: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1530: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1531: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1532: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1533: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1534: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1535: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1536: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1537: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1538: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1539: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1540: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1541: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1542: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1543: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1544: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1545: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1546: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1547: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1548: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1549: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1550: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1551: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1552: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1553: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1554: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1555: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1556: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1557: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1558: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1559: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1560: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1561: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1562: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1563: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1564: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1565: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1566: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1567: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1568: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1569: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1570: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1571: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1572: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1573: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1574: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1575: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1576: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1577: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1578: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1579: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1580: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1581: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1582: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1583: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1584: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1585: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1586: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1587: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1588: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1589: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1590: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1591: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1592: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1593: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1594: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1595: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1596: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1597: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1598: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1599: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1600: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1601: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1602: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1603: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1604: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1605: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1606: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1607: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1608: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1609: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1610: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1611: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1612: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1613: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1614: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1615: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1616: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1617: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1618: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1619: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1620: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1621: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1622: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1623: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1624: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1625: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1626: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1627: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1628: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1629: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1630: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1631: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1632: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1633: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1634: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1635: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1636: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1637: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1638: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1639: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1640: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1641: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1642: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1643: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1644: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1645: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1646: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1647: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1648: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1649: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1650: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1651: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1652: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1653: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1654: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1655: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1656: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1657: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1658: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1659: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1660: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1661: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1662: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1663: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1664: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1665: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1666: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1667: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1668: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1669: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1670: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1671: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1672: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1673: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1674: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1675: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1676: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1677: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1678: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1679: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1680: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1681: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1682: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1683: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1684: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1685: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1686: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1687: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1688: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1689: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1690: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1691: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1692: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1693: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1694: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1695: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1696: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1697: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1698: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1699: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1700: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1701: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1702: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1703: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1704: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1705: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1706: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1707: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1708: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1709: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1710: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1711: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1712: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1713: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1714: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1715: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1716: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1717: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1718: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1719: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1720: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1721: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1722: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1723: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1724: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1725: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1726: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1727: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1728: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1729: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1730: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1731: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1732: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1733: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1734: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1735: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1736: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1737: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1738: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1739: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1740: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1741: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1742: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1743: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1744: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1745: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1746: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1747: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1748: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1749: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1750: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1751: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1752: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1753: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1754: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1755: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1756: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1757: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1758: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1759: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1760: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1761: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1762: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1763: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1764: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1765: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1766: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1767: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1768: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1769: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1770: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1771: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1772: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1773: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1774: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1775: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1776: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1777: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1778: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1779: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1780: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1781: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1782: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1783: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1784: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1785: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1786: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1787: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1788: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1789: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1790: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1791: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1792: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1793: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1794: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1795: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1796: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1797: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1798: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1799: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1800: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1801: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1802: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1803: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1804: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1805: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1806: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1807: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1808: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1809: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1810: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1811: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1812: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1813: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1814: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1815: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1816: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1817: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1818: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1819: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1820: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1821: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1822: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1823: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1824: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1825: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1826: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1827: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1828: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1829: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1830: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1831: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1832: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1833: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1834: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1835: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1836: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1837: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1838: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1839: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1840: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1841: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1842: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1843: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1844: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1845: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1846: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1847: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1848: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1849: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1850: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1851: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1852: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1853: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1854: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1855: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1856: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1857: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1858: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1859: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1860: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1861: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1862: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1863: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1864: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1865: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1866: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1867: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1868: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1869: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1870: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1871: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1872: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1873: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1874: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1875: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1876: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1877: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1878: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1879: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1880: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1881: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1882: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1883: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1884: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1885: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1886: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1887: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1888: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1889: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1890: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1891: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1892: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1893: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1894: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1895: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1896: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1897: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1898: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1899: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1900: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1901: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1902: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1903: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1904: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1905: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1906: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1907: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1908: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1909: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1910: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1911: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1912: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1913: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1914: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1915: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1916: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1917: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1918: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1919: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1920: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1921: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1922: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1923: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1924: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1925: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1926: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1927: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1928: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1929: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1930: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1931: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1932: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1933: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1934: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1935: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1936: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1937: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1938: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1939: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1940: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1941: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1942: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1943: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1944: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1945: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1946: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1947: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1948: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1949: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1950: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1951: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1952: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1953: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1954: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1955: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1956: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1957: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1958: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1959: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1960: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1961: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1962: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1963: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1964: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1965: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1966: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1967: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1968: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1969: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1970: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1971: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1972: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1973: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1974: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1975: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1976: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1977: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1978: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1979: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1980: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1981: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1982: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1983: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1984: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1985: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1986: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1987: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1988: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1989: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1990: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1991: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1992: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1993: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1994: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1995: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1996: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1997: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1998: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 1999: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2000: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2001: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2002: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2003: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2004: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2005: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2006: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2007: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2008: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2009: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2010: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2011: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2012: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2013: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2014: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2015: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2016: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2017: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2018: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2019: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2020: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2021: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2022: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2023: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2024: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2025: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2026: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2027: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2028: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2029: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2030: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2031: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2032: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2033: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2034: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2035: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2036: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2037: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2038: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2039: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2040: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2041: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2042: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2043: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2044: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2045: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2046: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2047: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2048: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2049: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2050: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2051: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2052: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2053: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2054: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2055: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2056: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2057: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2058: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2059: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2060: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2061: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2062: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2063: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2064: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2065: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2066: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2067: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2068: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2069: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2070: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2071: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2072: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2073: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2074: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2075: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2076: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2077: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2078: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2079: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2080: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2081: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2082: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2083: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2084: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2085: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2086: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2087: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2088: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2089: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2090: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2091: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2092: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2093: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2094: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2095: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2096: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2097: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2098: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2099: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2100: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2101: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2102: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2103: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2104: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2105: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2106: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2107: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2108: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2109: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2110: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2111: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2112: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2113: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2114: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2115: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2116: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2117: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2118: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2119: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2120: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2121: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2122: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2123: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2124: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2125: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2126: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2127: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2128: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2129: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2130: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2131: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2132: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2133: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2134: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2135: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2136: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2137: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2138: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2139: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2140: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2141: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2142: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2143: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2144: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2145: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2146: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2147: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2148: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2149: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2150: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2151: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2152: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2153: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2154: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2155: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2156: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2157: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2158: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2159: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2160: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2161: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2162: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2163: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2164: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2165: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2166: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2167: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2168: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2169: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2170: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2171: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2172: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2173: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2174: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2175: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2176: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2177: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2178: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2179: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2180: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2181: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2182: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2183: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2184: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2185: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2186: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2187: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2188: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2189: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2190: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2191: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2192: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2193: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2194: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2195: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2196: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2197: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2198: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2199: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2200: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2201: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2202: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2203: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2204: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2205: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2206: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2207: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2208: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2209: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2210: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2211: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2212: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2213: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2214: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2215: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2216: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2217: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2218: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2219: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2220: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2221: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2222: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2223: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2224: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2225: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2226: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2227: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2228: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2229: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2230: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2231: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2232: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2233: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2234: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2235: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2236: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2237: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2238: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2239: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2240: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2241: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2242: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2243: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2244: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2245: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2246: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2247: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2248: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2249: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2250: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2251: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2252: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2253: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2254: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2255: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2256: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2257: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2258: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2259: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2260: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2261: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2262: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2263: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2264: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2265: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2266: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2267: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2268: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2269: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2270: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2271: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2272: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2273: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2274: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2275: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2276: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2277: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2278: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2279: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2280: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2281: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2282: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2283: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2284: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2285: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2286: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2287: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2288: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2289: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2290: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2291: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2292: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2293: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2294: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2295: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2296: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2297: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2298: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2299: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2300: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2301: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2302: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2303: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2304: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2305: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2306: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2307: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2308: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2309: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2310: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2311: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2312: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2313: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2314: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2315: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2316: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2317: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2318: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2319: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2320: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2321: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2322: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2323: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2324: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2325: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2326: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2327: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2328: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2329: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2330: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2331: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2332: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2333: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2334: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2335: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2336: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2337: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2338: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2339: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2340: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2341: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2342: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2343: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2344: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2345: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2346: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2347: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2348: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2349: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2350: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2351: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2352: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2353: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2354: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2355: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2356: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2357: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2358: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2359: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2360: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2361: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2362: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2363: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2364: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2365: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2366: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2367: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2368: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2369: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2370: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2371: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2372: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2373: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2374: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2375: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2376: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2377: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2378: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2379: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2380: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2381: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2382: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2383: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2384: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2385: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2386: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2387: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2388: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2389: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2390: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2391: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2392: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2393: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2394: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2395: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2396: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2397: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2398: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2399: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2400: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2401: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2402: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2403: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2404: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2405: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2406: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2407: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2408: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2409: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2410: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2411: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2412: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2413: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2414: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2415: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2416: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2417: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2418: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2419: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2420: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2421: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2422: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2423: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2424: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2425: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2426: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2427: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2428: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2429: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2430: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2431: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2432: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2433: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2434: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2435: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2436: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2437: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2438: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2439: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2440: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2441: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2442: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2443: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2444: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2445: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2446: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2447: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2448: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2449: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2450: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2451: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2452: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2453: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2454: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2455: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2456: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2457: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2458: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2459: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2460: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2461: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2462: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2463: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2464: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2465: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2466: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2467: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2468: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2469: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2470: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2471: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2472: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2473: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2474: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2475: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2476: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2477: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2478: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2479: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2480: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2481: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2482: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2483: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2484: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2485: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2486: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2487: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2488: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2489: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2490: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2491: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2492: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2493: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2494: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2495: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2496: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2497: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2498: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2499: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
    "Afirmacao 2500: minha mente opera com clareza absoluta, foco profundo e autocontrole inabalavel.",
]

PERFIS_TATICA = {
    "perfil_0001": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_1"},
    "perfil_0002": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_2"},
    "perfil_0003": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_3"},
    "perfil_0004": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_4"},
    "perfil_0005": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_5"},
    "perfil_0006": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_6"},
    "perfil_0007": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_7"},
    "perfil_0008": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_8"},
    "perfil_0009": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_9"},
    "perfil_0010": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_10"},
    "perfil_0011": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_11"},
    "perfil_0012": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_0"},
    "perfil_0013": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_1"},
    "perfil_0014": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_2"},
    "perfil_0015": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_3"},
    "perfil_0016": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_4"},
    "perfil_0017": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_5"},
    "perfil_0018": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_6"},
    "perfil_0019": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_7"},
    "perfil_0020": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_8"},
    "perfil_0021": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_9"},
    "perfil_0022": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_10"},
    "perfil_0023": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_11"},
    "perfil_0024": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_0"},
    "perfil_0025": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_1"},
    "perfil_0026": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_2"},
    "perfil_0027": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_3"},
    "perfil_0028": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_4"},
    "perfil_0029": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_5"},
    "perfil_0030": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_6"},
    "perfil_0031": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_7"},
    "perfil_0032": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_8"},
    "perfil_0033": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_9"},
    "perfil_0034": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_10"},
    "perfil_0035": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_11"},
    "perfil_0036": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_0"},
    "perfil_0037": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_1"},
    "perfil_0038": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_2"},
    "perfil_0039": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_3"},
    "perfil_0040": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_4"},
    "perfil_0041": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_5"},
    "perfil_0042": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_6"},
    "perfil_0043": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_7"},
    "perfil_0044": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_8"},
    "perfil_0045": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_9"},
    "perfil_0046": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_10"},
    "perfil_0047": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_11"},
    "perfil_0048": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_0"},
    "perfil_0049": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_1"},
    "perfil_0050": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_2"},
    "perfil_0051": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_3"},
    "perfil_0052": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_4"},
    "perfil_0053": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_5"},
    "perfil_0054": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_6"},
    "perfil_0055": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_7"},
    "perfil_0056": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_8"},
    "perfil_0057": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_9"},
    "perfil_0058": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_10"},
    "perfil_0059": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_11"},
    "perfil_0060": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_0"},
    "perfil_0061": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_1"},
    "perfil_0062": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_2"},
    "perfil_0063": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_3"},
    "perfil_0064": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_4"},
    "perfil_0065": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_5"},
    "perfil_0066": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_6"},
    "perfil_0067": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_7"},
    "perfil_0068": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_8"},
    "perfil_0069": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_9"},
    "perfil_0070": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_10"},
    "perfil_0071": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_11"},
    "perfil_0072": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_0"},
    "perfil_0073": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_1"},
    "perfil_0074": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_2"},
    "perfil_0075": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_3"},
    "perfil_0076": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_4"},
    "perfil_0077": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_5"},
    "perfil_0078": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_6"},
    "perfil_0079": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_7"},
    "perfil_0080": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_8"},
    "perfil_0081": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_9"},
    "perfil_0082": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_10"},
    "perfil_0083": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_11"},
    "perfil_0084": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_0"},
    "perfil_0085": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_1"},
    "perfil_0086": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_2"},
    "perfil_0087": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_3"},
    "perfil_0088": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_4"},
    "perfil_0089": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_5"},
    "perfil_0090": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_6"},
    "perfil_0091": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_7"},
    "perfil_0092": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_8"},
    "perfil_0093": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_9"},
    "perfil_0094": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_10"},
    "perfil_0095": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_11"},
    "perfil_0096": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_0"},
    "perfil_0097": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_1"},
    "perfil_0098": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_2"},
    "perfil_0099": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_3"},
    "perfil_0100": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_4"},
    "perfil_0101": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_5"},
    "perfil_0102": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_6"},
    "perfil_0103": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_7"},
    "perfil_0104": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_8"},
    "perfil_0105": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_9"},
    "perfil_0106": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_10"},
    "perfil_0107": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_11"},
    "perfil_0108": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_0"},
    "perfil_0109": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_1"},
    "perfil_0110": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_2"},
    "perfil_0111": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_3"},
    "perfil_0112": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_4"},
    "perfil_0113": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_5"},
    "perfil_0114": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_6"},
    "perfil_0115": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_7"},
    "perfil_0116": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_8"},
    "perfil_0117": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_9"},
    "perfil_0118": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_10"},
    "perfil_0119": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_11"},
    "perfil_0120": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_0"},
    "perfil_0121": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_1"},
    "perfil_0122": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_2"},
    "perfil_0123": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_3"},
    "perfil_0124": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_4"},
    "perfil_0125": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_5"},
    "perfil_0126": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_6"},
    "perfil_0127": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_7"},
    "perfil_0128": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_8"},
    "perfil_0129": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_9"},
    "perfil_0130": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_10"},
    "perfil_0131": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_11"},
    "perfil_0132": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_0"},
    "perfil_0133": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_1"},
    "perfil_0134": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_2"},
    "perfil_0135": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_3"},
    "perfil_0136": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_4"},
    "perfil_0137": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_5"},
    "perfil_0138": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_6"},
    "perfil_0139": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_7"},
    "perfil_0140": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_8"},
    "perfil_0141": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_9"},
    "perfil_0142": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_10"},
    "perfil_0143": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_11"},
    "perfil_0144": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_0"},
    "perfil_0145": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_1"},
    "perfil_0146": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_2"},
    "perfil_0147": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_3"},
    "perfil_0148": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_4"},
    "perfil_0149": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_5"},
    "perfil_0150": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_6"},
    "perfil_0151": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_7"},
    "perfil_0152": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_8"},
    "perfil_0153": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_9"},
    "perfil_0154": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_10"},
    "perfil_0155": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_11"},
    "perfil_0156": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_0"},
    "perfil_0157": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_1"},
    "perfil_0158": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_2"},
    "perfil_0159": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_3"},
    "perfil_0160": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_4"},
    "perfil_0161": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_5"},
    "perfil_0162": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_6"},
    "perfil_0163": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_7"},
    "perfil_0164": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_8"},
    "perfil_0165": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_9"},
    "perfil_0166": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_10"},
    "perfil_0167": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_11"},
    "perfil_0168": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_0"},
    "perfil_0169": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_1"},
    "perfil_0170": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_2"},
    "perfil_0171": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_3"},
    "perfil_0172": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_4"},
    "perfil_0173": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_5"},
    "perfil_0174": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_6"},
    "perfil_0175": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_7"},
    "perfil_0176": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_8"},
    "perfil_0177": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_9"},
    "perfil_0178": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_10"},
    "perfil_0179": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_11"},
    "perfil_0180": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_0"},
    "perfil_0181": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_1"},
    "perfil_0182": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_2"},
    "perfil_0183": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_3"},
    "perfil_0184": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_4"},
    "perfil_0185": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_5"},
    "perfil_0186": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_6"},
    "perfil_0187": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_7"},
    "perfil_0188": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_8"},
    "perfil_0189": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_9"},
    "perfil_0190": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_10"},
    "perfil_0191": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_11"},
    "perfil_0192": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_0"},
    "perfil_0193": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_1"},
    "perfil_0194": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_2"},
    "perfil_0195": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_3"},
    "perfil_0196": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_4"},
    "perfil_0197": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_5"},
    "perfil_0198": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_6"},
    "perfil_0199": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_7"},
    "perfil_0200": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_8"},
    "perfil_0201": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_9"},
    "perfil_0202": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_10"},
    "perfil_0203": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_11"},
    "perfil_0204": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_0"},
    "perfil_0205": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_1"},
    "perfil_0206": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_2"},
    "perfil_0207": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_3"},
    "perfil_0208": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_4"},
    "perfil_0209": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_5"},
    "perfil_0210": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_6"},
    "perfil_0211": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_7"},
    "perfil_0212": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_8"},
    "perfil_0213": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_9"},
    "perfil_0214": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_10"},
    "perfil_0215": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_11"},
    "perfil_0216": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_0"},
    "perfil_0217": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_1"},
    "perfil_0218": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_2"},
    "perfil_0219": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_3"},
    "perfil_0220": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_4"},
    "perfil_0221": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_5"},
    "perfil_0222": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_6"},
    "perfil_0223": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_7"},
    "perfil_0224": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_8"},
    "perfil_0225": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_9"},
    "perfil_0226": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_10"},
    "perfil_0227": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_11"},
    "perfil_0228": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_0"},
    "perfil_0229": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_1"},
    "perfil_0230": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_2"},
    "perfil_0231": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_3"},
    "perfil_0232": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_4"},
    "perfil_0233": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_5"},
    "perfil_0234": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_6"},
    "perfil_0235": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_7"},
    "perfil_0236": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_8"},
    "perfil_0237": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_9"},
    "perfil_0238": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_10"},
    "perfil_0239": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_11"},
    "perfil_0240": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_0"},
    "perfil_0241": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_1"},
    "perfil_0242": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_2"},
    "perfil_0243": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_3"},
    "perfil_0244": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_4"},
    "perfil_0245": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_5"},
    "perfil_0246": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_6"},
    "perfil_0247": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_7"},
    "perfil_0248": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_8"},
    "perfil_0249": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_9"},
    "perfil_0250": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_10"},
    "perfil_0251": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_11"},
    "perfil_0252": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_0"},
    "perfil_0253": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_1"},
    "perfil_0254": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_2"},
    "perfil_0255": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_3"},
    "perfil_0256": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_4"},
    "perfil_0257": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_5"},
    "perfil_0258": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_6"},
    "perfil_0259": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_7"},
    "perfil_0260": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_8"},
    "perfil_0261": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_9"},
    "perfil_0262": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_10"},
    "perfil_0263": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_11"},
    "perfil_0264": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_0"},
    "perfil_0265": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_1"},
    "perfil_0266": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_2"},
    "perfil_0267": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_3"},
    "perfil_0268": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_4"},
    "perfil_0269": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_5"},
    "perfil_0270": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_6"},
    "perfil_0271": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_7"},
    "perfil_0272": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_8"},
    "perfil_0273": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_9"},
    "perfil_0274": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_10"},
    "perfil_0275": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_11"},
    "perfil_0276": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_0"},
    "perfil_0277": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_1"},
    "perfil_0278": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_2"},
    "perfil_0279": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_3"},
    "perfil_0280": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_4"},
    "perfil_0281": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_5"},
    "perfil_0282": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_6"},
    "perfil_0283": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_7"},
    "perfil_0284": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_8"},
    "perfil_0285": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_9"},
    "perfil_0286": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_10"},
    "perfil_0287": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_11"},
    "perfil_0288": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_0"},
    "perfil_0289": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_1"},
    "perfil_0290": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_2"},
    "perfil_0291": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_3"},
    "perfil_0292": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_4"},
    "perfil_0293": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_5"},
    "perfil_0294": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_6"},
    "perfil_0295": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_7"},
    "perfil_0296": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_8"},
    "perfil_0297": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_9"},
    "perfil_0298": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_10"},
    "perfil_0299": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_11"},
    "perfil_0300": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_0"},
    "perfil_0301": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_1"},
    "perfil_0302": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_2"},
    "perfil_0303": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_3"},
    "perfil_0304": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_4"},
    "perfil_0305": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_5"},
    "perfil_0306": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_6"},
    "perfil_0307": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_7"},
    "perfil_0308": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_8"},
    "perfil_0309": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_9"},
    "perfil_0310": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_10"},
    "perfil_0311": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_11"},
    "perfil_0312": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_0"},
    "perfil_0313": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_1"},
    "perfil_0314": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_2"},
    "perfil_0315": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_3"},
    "perfil_0316": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_4"},
    "perfil_0317": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_5"},
    "perfil_0318": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_6"},
    "perfil_0319": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_7"},
    "perfil_0320": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_8"},
    "perfil_0321": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_9"},
    "perfil_0322": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_10"},
    "perfil_0323": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_11"},
    "perfil_0324": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_0"},
    "perfil_0325": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_1"},
    "perfil_0326": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_2"},
    "perfil_0327": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_3"},
    "perfil_0328": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_4"},
    "perfil_0329": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_5"},
    "perfil_0330": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_6"},
    "perfil_0331": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_7"},
    "perfil_0332": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_8"},
    "perfil_0333": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_9"},
    "perfil_0334": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_10"},
    "perfil_0335": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_11"},
    "perfil_0336": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_0"},
    "perfil_0337": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_1"},
    "perfil_0338": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_2"},
    "perfil_0339": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_3"},
    "perfil_0340": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_4"},
    "perfil_0341": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_5"},
    "perfil_0342": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_6"},
    "perfil_0343": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_7"},
    "perfil_0344": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_8"},
    "perfil_0345": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_9"},
    "perfil_0346": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_10"},
    "perfil_0347": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_11"},
    "perfil_0348": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_0"},
    "perfil_0349": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_1"},
    "perfil_0350": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_2"},
    "perfil_0351": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_3"},
    "perfil_0352": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_4"},
    "perfil_0353": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_5"},
    "perfil_0354": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_6"},
    "perfil_0355": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_7"},
    "perfil_0356": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_8"},
    "perfil_0357": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_9"},
    "perfil_0358": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_10"},
    "perfil_0359": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_11"},
    "perfil_0360": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_0"},
    "perfil_0361": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_1"},
    "perfil_0362": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_2"},
    "perfil_0363": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_3"},
    "perfil_0364": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_4"},
    "perfil_0365": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_5"},
    "perfil_0366": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_6"},
    "perfil_0367": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_7"},
    "perfil_0368": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_8"},
    "perfil_0369": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_9"},
    "perfil_0370": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_10"},
    "perfil_0371": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_11"},
    "perfil_0372": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_0"},
    "perfil_0373": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_1"},
    "perfil_0374": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_2"},
    "perfil_0375": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_3"},
    "perfil_0376": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_4"},
    "perfil_0377": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_5"},
    "perfil_0378": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_6"},
    "perfil_0379": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_7"},
    "perfil_0380": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_8"},
    "perfil_0381": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_9"},
    "perfil_0382": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_10"},
    "perfil_0383": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_11"},
    "perfil_0384": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_0"},
    "perfil_0385": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_1"},
    "perfil_0386": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_2"},
    "perfil_0387": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_3"},
    "perfil_0388": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_4"},
    "perfil_0389": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_5"},
    "perfil_0390": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_6"},
    "perfil_0391": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_7"},
    "perfil_0392": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_8"},
    "perfil_0393": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_9"},
    "perfil_0394": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_10"},
    "perfil_0395": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_11"},
    "perfil_0396": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_0"},
    "perfil_0397": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_1"},
    "perfil_0398": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_2"},
    "perfil_0399": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_3"},
    "perfil_0400": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_4"},
    "perfil_0401": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_5"},
    "perfil_0402": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_6"},
    "perfil_0403": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_7"},
    "perfil_0404": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_8"},
    "perfil_0405": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_9"},
    "perfil_0406": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_10"},
    "perfil_0407": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_11"},
    "perfil_0408": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_0"},
    "perfil_0409": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_1"},
    "perfil_0410": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_2"},
    "perfil_0411": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_3"},
    "perfil_0412": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_4"},
    "perfil_0413": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_5"},
    "perfil_0414": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_6"},
    "perfil_0415": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_7"},
    "perfil_0416": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_8"},
    "perfil_0417": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_9"},
    "perfil_0418": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_10"},
    "perfil_0419": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_11"},
    "perfil_0420": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_0"},
    "perfil_0421": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_1"},
    "perfil_0422": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_2"},
    "perfil_0423": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_3"},
    "perfil_0424": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_4"},
    "perfil_0425": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_5"},
    "perfil_0426": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_6"},
    "perfil_0427": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_7"},
    "perfil_0428": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_8"},
    "perfil_0429": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_9"},
    "perfil_0430": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_10"},
    "perfil_0431": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_11"},
    "perfil_0432": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_0"},
    "perfil_0433": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_1"},
    "perfil_0434": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_2"},
    "perfil_0435": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_3"},
    "perfil_0436": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_4"},
    "perfil_0437": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_5"},
    "perfil_0438": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_6"},
    "perfil_0439": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_7"},
    "perfil_0440": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_8"},
    "perfil_0441": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_9"},
    "perfil_0442": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_10"},
    "perfil_0443": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_11"},
    "perfil_0444": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_0"},
    "perfil_0445": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_1"},
    "perfil_0446": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_2"},
    "perfil_0447": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_3"},
    "perfil_0448": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_4"},
    "perfil_0449": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_5"},
    "perfil_0450": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_6"},
    "perfil_0451": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_7"},
    "perfil_0452": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_8"},
    "perfil_0453": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_9"},
    "perfil_0454": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_10"},
    "perfil_0455": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_11"},
    "perfil_0456": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_0"},
    "perfil_0457": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_1"},
    "perfil_0458": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_2"},
    "perfil_0459": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_3"},
    "perfil_0460": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_4"},
    "perfil_0461": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_5"},
    "perfil_0462": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_6"},
    "perfil_0463": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_7"},
    "perfil_0464": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_8"},
    "perfil_0465": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_9"},
    "perfil_0466": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_10"},
    "perfil_0467": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_11"},
    "perfil_0468": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_0"},
    "perfil_0469": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_1"},
    "perfil_0470": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_2"},
    "perfil_0471": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_3"},
    "perfil_0472": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_4"},
    "perfil_0473": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_5"},
    "perfil_0474": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_6"},
    "perfil_0475": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_7"},
    "perfil_0476": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_8"},
    "perfil_0477": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_9"},
    "perfil_0478": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_10"},
    "perfil_0479": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_11"},
    "perfil_0480": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_0"},
    "perfil_0481": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_1"},
    "perfil_0482": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_2"},
    "perfil_0483": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_3"},
    "perfil_0484": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_4"},
    "perfil_0485": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_5"},
    "perfil_0486": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_6"},
    "perfil_0487": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_7"},
    "perfil_0488": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_8"},
    "perfil_0489": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_9"},
    "perfil_0490": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_10"},
    "perfil_0491": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_11"},
    "perfil_0492": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_0"},
    "perfil_0493": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_1"},
    "perfil_0494": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_2"},
    "perfil_0495": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_3"},
    "perfil_0496": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_4"},
    "perfil_0497": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_5"},
    "perfil_0498": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_6"},
    "perfil_0499": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_7"},
    "perfil_0500": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_8"},
    "perfil_0501": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_9"},
    "perfil_0502": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_10"},
    "perfil_0503": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_11"},
    "perfil_0504": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_0"},
    "perfil_0505": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_1"},
    "perfil_0506": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_2"},
    "perfil_0507": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_3"},
    "perfil_0508": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_4"},
    "perfil_0509": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_5"},
    "perfil_0510": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_6"},
    "perfil_0511": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_7"},
    "perfil_0512": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_8"},
    "perfil_0513": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_9"},
    "perfil_0514": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_10"},
    "perfil_0515": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_11"},
    "perfil_0516": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_0"},
    "perfil_0517": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_1"},
    "perfil_0518": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_2"},
    "perfil_0519": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_3"},
    "perfil_0520": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_4"},
    "perfil_0521": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_5"},
    "perfil_0522": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_6"},
    "perfil_0523": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_7"},
    "perfil_0524": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_8"},
    "perfil_0525": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_9"},
    "perfil_0526": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_10"},
    "perfil_0527": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_11"},
    "perfil_0528": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_0"},
    "perfil_0529": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_1"},
    "perfil_0530": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_2"},
    "perfil_0531": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_3"},
    "perfil_0532": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_4"},
    "perfil_0533": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_5"},
    "perfil_0534": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_6"},
    "perfil_0535": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_7"},
    "perfil_0536": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_8"},
    "perfil_0537": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_9"},
    "perfil_0538": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_10"},
    "perfil_0539": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_11"},
    "perfil_0540": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_0"},
    "perfil_0541": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_1"},
    "perfil_0542": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_2"},
    "perfil_0543": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_3"},
    "perfil_0544": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_4"},
    "perfil_0545": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_5"},
    "perfil_0546": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_6"},
    "perfil_0547": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_7"},
    "perfil_0548": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_8"},
    "perfil_0549": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_9"},
    "perfil_0550": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_10"},
    "perfil_0551": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_11"},
    "perfil_0552": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_0"},
    "perfil_0553": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_1"},
    "perfil_0554": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_2"},
    "perfil_0555": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_3"},
    "perfil_0556": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_4"},
    "perfil_0557": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_5"},
    "perfil_0558": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_6"},
    "perfil_0559": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_7"},
    "perfil_0560": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_8"},
    "perfil_0561": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_9"},
    "perfil_0562": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_10"},
    "perfil_0563": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_11"},
    "perfil_0564": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_0"},
    "perfil_0565": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_1"},
    "perfil_0566": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_2"},
    "perfil_0567": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_3"},
    "perfil_0568": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_4"},
    "perfil_0569": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_5"},
    "perfil_0570": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_6"},
    "perfil_0571": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_7"},
    "perfil_0572": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_8"},
    "perfil_0573": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_9"},
    "perfil_0574": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_10"},
    "perfil_0575": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_11"},
    "perfil_0576": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_0"},
    "perfil_0577": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_1"},
    "perfil_0578": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_2"},
    "perfil_0579": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_3"},
    "perfil_0580": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_4"},
    "perfil_0581": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_5"},
    "perfil_0582": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_6"},
    "perfil_0583": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_7"},
    "perfil_0584": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_8"},
    "perfil_0585": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_9"},
    "perfil_0586": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_10"},
    "perfil_0587": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_11"},
    "perfil_0588": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_0"},
    "perfil_0589": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_1"},
    "perfil_0590": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_2"},
    "perfil_0591": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_3"},
    "perfil_0592": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_4"},
    "perfil_0593": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_5"},
    "perfil_0594": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_6"},
    "perfil_0595": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_7"},
    "perfil_0596": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_8"},
    "perfil_0597": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_9"},
    "perfil_0598": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_10"},
    "perfil_0599": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_11"},
    "perfil_0600": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_0"},
    "perfil_0601": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_1"},
    "perfil_0602": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_2"},
    "perfil_0603": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_3"},
    "perfil_0604": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_4"},
    "perfil_0605": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_5"},
    "perfil_0606": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_6"},
    "perfil_0607": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_7"},
    "perfil_0608": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_8"},
    "perfil_0609": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_9"},
    "perfil_0610": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_10"},
    "perfil_0611": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_11"},
    "perfil_0612": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_0"},
    "perfil_0613": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_1"},
    "perfil_0614": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_2"},
    "perfil_0615": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_3"},
    "perfil_0616": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_4"},
    "perfil_0617": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_5"},
    "perfil_0618": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_6"},
    "perfil_0619": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_7"},
    "perfil_0620": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_8"},
    "perfil_0621": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_9"},
    "perfil_0622": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_10"},
    "perfil_0623": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_11"},
    "perfil_0624": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_0"},
    "perfil_0625": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_1"},
    "perfil_0626": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_2"},
    "perfil_0627": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_3"},
    "perfil_0628": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_4"},
    "perfil_0629": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_5"},
    "perfil_0630": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_6"},
    "perfil_0631": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_7"},
    "perfil_0632": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_8"},
    "perfil_0633": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_9"},
    "perfil_0634": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_10"},
    "perfil_0635": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_11"},
    "perfil_0636": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_0"},
    "perfil_0637": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_1"},
    "perfil_0638": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_2"},
    "perfil_0639": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_3"},
    "perfil_0640": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_4"},
    "perfil_0641": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_5"},
    "perfil_0642": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_6"},
    "perfil_0643": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_7"},
    "perfil_0644": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_8"},
    "perfil_0645": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_9"},
    "perfil_0646": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_10"},
    "perfil_0647": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_11"},
    "perfil_0648": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_0"},
    "perfil_0649": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_1"},
    "perfil_0650": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_2"},
    "perfil_0651": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_3"},
    "perfil_0652": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_4"},
    "perfil_0653": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_5"},
    "perfil_0654": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_6"},
    "perfil_0655": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_7"},
    "perfil_0656": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_8"},
    "perfil_0657": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_9"},
    "perfil_0658": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_10"},
    "perfil_0659": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_11"},
    "perfil_0660": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_0"},
    "perfil_0661": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_1"},
    "perfil_0662": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_2"},
    "perfil_0663": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_3"},
    "perfil_0664": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_4"},
    "perfil_0665": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_5"},
    "perfil_0666": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_6"},
    "perfil_0667": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_7"},
    "perfil_0668": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_8"},
    "perfil_0669": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_9"},
    "perfil_0670": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_10"},
    "perfil_0671": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_11"},
    "perfil_0672": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_0"},
    "perfil_0673": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_1"},
    "perfil_0674": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_2"},
    "perfil_0675": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_3"},
    "perfil_0676": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_4"},
    "perfil_0677": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_5"},
    "perfil_0678": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_6"},
    "perfil_0679": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_7"},
    "perfil_0680": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_8"},
    "perfil_0681": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_9"},
    "perfil_0682": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_10"},
    "perfil_0683": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_11"},
    "perfil_0684": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_0"},
    "perfil_0685": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_1"},
    "perfil_0686": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_2"},
    "perfil_0687": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_3"},
    "perfil_0688": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_4"},
    "perfil_0689": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_5"},
    "perfil_0690": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_6"},
    "perfil_0691": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_7"},
    "perfil_0692": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_8"},
    "perfil_0693": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_9"},
    "perfil_0694": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_10"},
    "perfil_0695": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_11"},
    "perfil_0696": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_0"},
    "perfil_0697": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_1"},
    "perfil_0698": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_2"},
    "perfil_0699": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_3"},
    "perfil_0700": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_4"},
    "perfil_0701": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_5"},
    "perfil_0702": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_6"},
    "perfil_0703": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_7"},
    "perfil_0704": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_8"},
    "perfil_0705": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_9"},
    "perfil_0706": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_10"},
    "perfil_0707": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_11"},
    "perfil_0708": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_0"},
    "perfil_0709": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_1"},
    "perfil_0710": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_2"},
    "perfil_0711": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_3"},
    "perfil_0712": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_4"},
    "perfil_0713": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_5"},
    "perfil_0714": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_6"},
    "perfil_0715": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_7"},
    "perfil_0716": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_8"},
    "perfil_0717": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_9"},
    "perfil_0718": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_10"},
    "perfil_0719": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_11"},
    "perfil_0720": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_0"},
    "perfil_0721": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_1"},
    "perfil_0722": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_2"},
    "perfil_0723": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_3"},
    "perfil_0724": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_4"},
    "perfil_0725": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_5"},
    "perfil_0726": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_6"},
    "perfil_0727": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_7"},
    "perfil_0728": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_8"},
    "perfil_0729": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_9"},
    "perfil_0730": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_10"},
    "perfil_0731": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_11"},
    "perfil_0732": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_0"},
    "perfil_0733": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_1"},
    "perfil_0734": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_2"},
    "perfil_0735": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_3"},
    "perfil_0736": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_4"},
    "perfil_0737": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_5"},
    "perfil_0738": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_6"},
    "perfil_0739": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_7"},
    "perfil_0740": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_8"},
    "perfil_0741": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_9"},
    "perfil_0742": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_10"},
    "perfil_0743": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_11"},
    "perfil_0744": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_0"},
    "perfil_0745": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_1"},
    "perfil_0746": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_2"},
    "perfil_0747": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_3"},
    "perfil_0748": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_4"},
    "perfil_0749": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_5"},
    "perfil_0750": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_6"},
    "perfil_0751": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_7"},
    "perfil_0752": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_8"},
    "perfil_0753": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_9"},
    "perfil_0754": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_10"},
    "perfil_0755": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_11"},
    "perfil_0756": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_0"},
    "perfil_0757": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_1"},
    "perfil_0758": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_2"},
    "perfil_0759": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_3"},
    "perfil_0760": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_4"},
    "perfil_0761": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_5"},
    "perfil_0762": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_6"},
    "perfil_0763": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_7"},
    "perfil_0764": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_8"},
    "perfil_0765": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_9"},
    "perfil_0766": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_10"},
    "perfil_0767": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_11"},
    "perfil_0768": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_0"},
    "perfil_0769": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_1"},
    "perfil_0770": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_2"},
    "perfil_0771": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_3"},
    "perfil_0772": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_4"},
    "perfil_0773": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_5"},
    "perfil_0774": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_6"},
    "perfil_0775": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_7"},
    "perfil_0776": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_8"},
    "perfil_0777": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_9"},
    "perfil_0778": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_10"},
    "perfil_0779": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_11"},
    "perfil_0780": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_0"},
    "perfil_0781": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_1"},
    "perfil_0782": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_2"},
    "perfil_0783": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_3"},
    "perfil_0784": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_4"},
    "perfil_0785": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_5"},
    "perfil_0786": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_6"},
    "perfil_0787": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_7"},
    "perfil_0788": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_8"},
    "perfil_0789": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_9"},
    "perfil_0790": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_10"},
    "perfil_0791": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_11"},
    "perfil_0792": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_0"},
    "perfil_0793": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_1"},
    "perfil_0794": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_2"},
    "perfil_0795": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_3"},
    "perfil_0796": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_4"},
    "perfil_0797": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_5"},
    "perfil_0798": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_6"},
    "perfil_0799": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_7"},
    "perfil_0800": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_8"},
    "perfil_0801": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_9"},
    "perfil_0802": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_10"},
    "perfil_0803": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_11"},
    "perfil_0804": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_0"},
    "perfil_0805": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_1"},
    "perfil_0806": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_2"},
    "perfil_0807": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_3"},
    "perfil_0808": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_4"},
    "perfil_0809": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_5"},
    "perfil_0810": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_6"},
    "perfil_0811": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_7"},
    "perfil_0812": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_8"},
    "perfil_0813": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_9"},
    "perfil_0814": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_10"},
    "perfil_0815": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_11"},
    "perfil_0816": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_0"},
    "perfil_0817": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_1"},
    "perfil_0818": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_2"},
    "perfil_0819": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_3"},
    "perfil_0820": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_4"},
    "perfil_0821": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_5"},
    "perfil_0822": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_6"},
    "perfil_0823": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_7"},
    "perfil_0824": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_8"},
    "perfil_0825": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_9"},
    "perfil_0826": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_10"},
    "perfil_0827": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_11"},
    "perfil_0828": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_0"},
    "perfil_0829": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_1"},
    "perfil_0830": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_2"},
    "perfil_0831": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_3"},
    "perfil_0832": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_4"},
    "perfil_0833": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_5"},
    "perfil_0834": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_6"},
    "perfil_0835": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_7"},
    "perfil_0836": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_8"},
    "perfil_0837": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_9"},
    "perfil_0838": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_10"},
    "perfil_0839": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_11"},
    "perfil_0840": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_0"},
    "perfil_0841": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_1"},
    "perfil_0842": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_2"},
    "perfil_0843": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_3"},
    "perfil_0844": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_4"},
    "perfil_0845": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_5"},
    "perfil_0846": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_6"},
    "perfil_0847": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_7"},
    "perfil_0848": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_8"},
    "perfil_0849": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_9"},
    "perfil_0850": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_10"},
    "perfil_0851": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_11"},
    "perfil_0852": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_0"},
    "perfil_0853": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_1"},
    "perfil_0854": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_2"},
    "perfil_0855": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_3"},
    "perfil_0856": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_4"},
    "perfil_0857": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_5"},
    "perfil_0858": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_6"},
    "perfil_0859": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_7"},
    "perfil_0860": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_8"},
    "perfil_0861": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_9"},
    "perfil_0862": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_10"},
    "perfil_0863": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_11"},
    "perfil_0864": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_0"},
    "perfil_0865": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_1"},
    "perfil_0866": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_2"},
    "perfil_0867": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_3"},
    "perfil_0868": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_4"},
    "perfil_0869": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_5"},
    "perfil_0870": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_6"},
    "perfil_0871": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_7"},
    "perfil_0872": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_8"},
    "perfil_0873": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_9"},
    "perfil_0874": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_10"},
    "perfil_0875": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_11"},
    "perfil_0876": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_0"},
    "perfil_0877": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_1"},
    "perfil_0878": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_2"},
    "perfil_0879": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_3"},
    "perfil_0880": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_4"},
    "perfil_0881": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_5"},
    "perfil_0882": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_6"},
    "perfil_0883": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_7"},
    "perfil_0884": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_8"},
    "perfil_0885": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_9"},
    "perfil_0886": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_10"},
    "perfil_0887": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_11"},
    "perfil_0888": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_0"},
    "perfil_0889": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_1"},
    "perfil_0890": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_2"},
    "perfil_0891": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_3"},
    "perfil_0892": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_4"},
    "perfil_0893": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_5"},
    "perfil_0894": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_6"},
    "perfil_0895": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_7"},
    "perfil_0896": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_8"},
    "perfil_0897": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_9"},
    "perfil_0898": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_10"},
    "perfil_0899": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_11"},
    "perfil_0900": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_0"},
    "perfil_0901": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_1"},
    "perfil_0902": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_2"},
    "perfil_0903": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_3"},
    "perfil_0904": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_4"},
    "perfil_0905": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_5"},
    "perfil_0906": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_6"},
    "perfil_0907": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_7"},
    "perfil_0908": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_8"},
    "perfil_0909": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_9"},
    "perfil_0910": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_10"},
    "perfil_0911": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_11"},
    "perfil_0912": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_0"},
    "perfil_0913": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_1"},
    "perfil_0914": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_2"},
    "perfil_0915": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_3"},
    "perfil_0916": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_4"},
    "perfil_0917": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_5"},
    "perfil_0918": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_6"},
    "perfil_0919": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_7"},
    "perfil_0920": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_8"},
    "perfil_0921": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_9"},
    "perfil_0922": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_10"},
    "perfil_0923": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_11"},
    "perfil_0924": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_0"},
    "perfil_0925": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_1"},
    "perfil_0926": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_2"},
    "perfil_0927": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_3"},
    "perfil_0928": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_4"},
    "perfil_0929": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_5"},
    "perfil_0930": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_6"},
    "perfil_0931": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_7"},
    "perfil_0932": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_8"},
    "perfil_0933": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_9"},
    "perfil_0934": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_10"},
    "perfil_0935": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_11"},
    "perfil_0936": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_0"},
    "perfil_0937": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_1"},
    "perfil_0938": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_2"},
    "perfil_0939": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_3"},
    "perfil_0940": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_4"},
    "perfil_0941": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_5"},
    "perfil_0942": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_6"},
    "perfil_0943": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_7"},
    "perfil_0944": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_8"},
    "perfil_0945": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_9"},
    "perfil_0946": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_10"},
    "perfil_0947": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_11"},
    "perfil_0948": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_0"},
    "perfil_0949": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_1"},
    "perfil_0950": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_2"},
    "perfil_0951": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_3"},
    "perfil_0952": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_4"},
    "perfil_0953": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_5"},
    "perfil_0954": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_6"},
    "perfil_0955": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_7"},
    "perfil_0956": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_8"},
    "perfil_0957": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_9"},
    "perfil_0958": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_10"},
    "perfil_0959": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_11"},
    "perfil_0960": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_0"},
    "perfil_0961": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_1"},
    "perfil_0962": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_2"},
    "perfil_0963": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_3"},
    "perfil_0964": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_4"},
    "perfil_0965": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_5"},
    "perfil_0966": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_6"},
    "perfil_0967": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_7"},
    "perfil_0968": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_8"},
    "perfil_0969": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_9"},
    "perfil_0970": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_10"},
    "perfil_0971": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_11"},
    "perfil_0972": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_0"},
    "perfil_0973": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_1"},
    "perfil_0974": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_2"},
    "perfil_0975": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_3"},
    "perfil_0976": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_4"},
    "perfil_0977": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_5"},
    "perfil_0978": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_6"},
    "perfil_0979": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_7"},
    "perfil_0980": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_8"},
    "perfil_0981": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_9"},
    "perfil_0982": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_10"},
    "perfil_0983": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_11"},
    "perfil_0984": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_0"},
    "perfil_0985": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_1"},
    "perfil_0986": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_2"},
    "perfil_0987": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_3"},
    "perfil_0988": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_4"},
    "perfil_0989": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_5"},
    "perfil_0990": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_6"},
    "perfil_0991": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_7"},
    "perfil_0992": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_8"},
    "perfil_0993": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_9"},
    "perfil_0994": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_10"},
    "perfil_0995": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_11"},
    "perfil_0996": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_0"},
    "perfil_0997": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_1"},
    "perfil_0998": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_2"},
    "perfil_0999": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_3"},
    "perfil_1000": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_4"},
    "perfil_1001": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_5"},
    "perfil_1002": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_6"},
    "perfil_1003": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_7"},
    "perfil_1004": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_8"},
    "perfil_1005": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_9"},
    "perfil_1006": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_10"},
    "perfil_1007": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_11"},
    "perfil_1008": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_0"},
    "perfil_1009": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_1"},
    "perfil_1010": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_2"},
    "perfil_1011": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_3"},
    "perfil_1012": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_4"},
    "perfil_1013": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_5"},
    "perfil_1014": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_6"},
    "perfil_1015": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_7"},
    "perfil_1016": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_8"},
    "perfil_1017": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_9"},
    "perfil_1018": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_10"},
    "perfil_1019": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_11"},
    "perfil_1020": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_0"},
    "perfil_1021": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_1"},
    "perfil_1022": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_2"},
    "perfil_1023": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_3"},
    "perfil_1024": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_4"},
    "perfil_1025": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_5"},
    "perfil_1026": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_6"},
    "perfil_1027": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_7"},
    "perfil_1028": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_8"},
    "perfil_1029": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_9"},
    "perfil_1030": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_10"},
    "perfil_1031": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_11"},
    "perfil_1032": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_0"},
    "perfil_1033": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_1"},
    "perfil_1034": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_2"},
    "perfil_1035": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_3"},
    "perfil_1036": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_4"},
    "perfil_1037": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_5"},
    "perfil_1038": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_6"},
    "perfil_1039": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_7"},
    "perfil_1040": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_8"},
    "perfil_1041": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_9"},
    "perfil_1042": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_10"},
    "perfil_1043": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_11"},
    "perfil_1044": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_0"},
    "perfil_1045": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_1"},
    "perfil_1046": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_2"},
    "perfil_1047": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_3"},
    "perfil_1048": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_4"},
    "perfil_1049": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_5"},
    "perfil_1050": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_6"},
    "perfil_1051": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_7"},
    "perfil_1052": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_8"},
    "perfil_1053": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_9"},
    "perfil_1054": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_10"},
    "perfil_1055": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_11"},
    "perfil_1056": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_0"},
    "perfil_1057": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_1"},
    "perfil_1058": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_2"},
    "perfil_1059": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_3"},
    "perfil_1060": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_4"},
    "perfil_1061": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_5"},
    "perfil_1062": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_6"},
    "perfil_1063": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_7"},
    "perfil_1064": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_8"},
    "perfil_1065": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_9"},
    "perfil_1066": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_10"},
    "perfil_1067": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_11"},
    "perfil_1068": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_0"},
    "perfil_1069": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_1"},
    "perfil_1070": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_2"},
    "perfil_1071": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_3"},
    "perfil_1072": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_4"},
    "perfil_1073": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_5"},
    "perfil_1074": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_6"},
    "perfil_1075": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_7"},
    "perfil_1076": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_8"},
    "perfil_1077": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_9"},
    "perfil_1078": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_10"},
    "perfil_1079": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_11"},
    "perfil_1080": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_0"},
    "perfil_1081": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_1"},
    "perfil_1082": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_2"},
    "perfil_1083": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_3"},
    "perfil_1084": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_4"},
    "perfil_1085": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_5"},
    "perfil_1086": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_6"},
    "perfil_1087": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_7"},
    "perfil_1088": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_8"},
    "perfil_1089": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_9"},
    "perfil_1090": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_10"},
    "perfil_1091": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_11"},
    "perfil_1092": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_0"},
    "perfil_1093": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_1"},
    "perfil_1094": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_2"},
    "perfil_1095": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_3"},
    "perfil_1096": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_4"},
    "perfil_1097": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_5"},
    "perfil_1098": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_6"},
    "perfil_1099": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_7"},
    "perfil_1100": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_8"},
    "perfil_1101": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_9"},
    "perfil_1102": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_10"},
    "perfil_1103": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_11"},
    "perfil_1104": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_0"},
    "perfil_1105": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_1"},
    "perfil_1106": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_2"},
    "perfil_1107": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_3"},
    "perfil_1108": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_4"},
    "perfil_1109": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_5"},
    "perfil_1110": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_6"},
    "perfil_1111": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_7"},
    "perfil_1112": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_8"},
    "perfil_1113": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_9"},
    "perfil_1114": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_10"},
    "perfil_1115": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_11"},
    "perfil_1116": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_0"},
    "perfil_1117": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_1"},
    "perfil_1118": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_2"},
    "perfil_1119": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_3"},
    "perfil_1120": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_4"},
    "perfil_1121": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_5"},
    "perfil_1122": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_6"},
    "perfil_1123": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_7"},
    "perfil_1124": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_8"},
    "perfil_1125": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_9"},
    "perfil_1126": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_10"},
    "perfil_1127": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_11"},
    "perfil_1128": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_0"},
    "perfil_1129": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_1"},
    "perfil_1130": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_2"},
    "perfil_1131": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_3"},
    "perfil_1132": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_4"},
    "perfil_1133": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_5"},
    "perfil_1134": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_6"},
    "perfil_1135": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_7"},
    "perfil_1136": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_8"},
    "perfil_1137": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_9"},
    "perfil_1138": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_10"},
    "perfil_1139": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_11"},
    "perfil_1140": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_0"},
    "perfil_1141": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_1"},
    "perfil_1142": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_2"},
    "perfil_1143": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_3"},
    "perfil_1144": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_4"},
    "perfil_1145": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_5"},
    "perfil_1146": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_6"},
    "perfil_1147": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_7"},
    "perfil_1148": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_8"},
    "perfil_1149": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_9"},
    "perfil_1150": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_10"},
    "perfil_1151": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_11"},
    "perfil_1152": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_0"},
    "perfil_1153": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_1"},
    "perfil_1154": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_2"},
    "perfil_1155": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_3"},
    "perfil_1156": {"foco": "alto", "latencia_ms": 41, "setor": "rede_global_4"},
    "perfil_1157": {"foco": "alto", "latencia_ms": 42, "setor": "rede_global_5"},
    "perfil_1158": {"foco": "alto", "latencia_ms": 43, "setor": "rede_global_6"},
    "perfil_1159": {"foco": "alto", "latencia_ms": 44, "setor": "rede_global_7"},
    "perfil_1160": {"foco": "alto", "latencia_ms": 45, "setor": "rede_global_8"},
    "perfil_1161": {"foco": "alto", "latencia_ms": 46, "setor": "rede_global_9"},
    "perfil_1162": {"foco": "alto", "latencia_ms": 47, "setor": "rede_global_10"},
    "perfil_1163": {"foco": "alto", "latencia_ms": 48, "setor": "rede_global_11"},
    "perfil_1164": {"foco": "alto", "latencia_ms": 49, "setor": "rede_global_0"},
    "perfil_1165": {"foco": "alto", "latencia_ms": 50, "setor": "rede_global_1"},
    "perfil_1166": {"foco": "alto", "latencia_ms": 51, "setor": "rede_global_2"},
    "perfil_1167": {"foco": "alto", "latencia_ms": 52, "setor": "rede_global_3"},
    "perfil_1168": {"foco": "alto", "latencia_ms": 53, "setor": "rede_global_4"},
    "perfil_1169": {"foco": "alto", "latencia_ms": 54, "setor": "rede_global_5"},
    "perfil_1170": {"foco": "alto", "latencia_ms": 10, "setor": "rede_global_6"},
    "perfil_1171": {"foco": "alto", "latencia_ms": 11, "setor": "rede_global_7"},
    "perfil_1172": {"foco": "alto", "latencia_ms": 12, "setor": "rede_global_8"},
    "perfil_1173": {"foco": "alto", "latencia_ms": 13, "setor": "rede_global_9"},
    "perfil_1174": {"foco": "alto", "latencia_ms": 14, "setor": "rede_global_10"},
    "perfil_1175": {"foco": "alto", "latencia_ms": 15, "setor": "rede_global_11"},
    "perfil_1176": {"foco": "alto", "latencia_ms": 16, "setor": "rede_global_0"},
    "perfil_1177": {"foco": "alto", "latencia_ms": 17, "setor": "rede_global_1"},
    "perfil_1178": {"foco": "alto", "latencia_ms": 18, "setor": "rede_global_2"},
    "perfil_1179": {"foco": "alto", "latencia_ms": 19, "setor": "rede_global_3"},
    "perfil_1180": {"foco": "alto", "latencia_ms": 20, "setor": "rede_global_4"},
    "perfil_1181": {"foco": "alto", "latencia_ms": 21, "setor": "rede_global_5"},
    "perfil_1182": {"foco": "alto", "latencia_ms": 22, "setor": "rede_global_6"},
    "perfil_1183": {"foco": "alto", "latencia_ms": 23, "setor": "rede_global_7"},
    "perfil_1184": {"foco": "alto", "latencia_ms": 24, "setor": "rede_global_8"},
    "perfil_1185": {"foco": "alto", "latencia_ms": 25, "setor": "rede_global_9"},
    "perfil_1186": {"foco": "alto", "latencia_ms": 26, "setor": "rede_global_10"},
    "perfil_1187": {"foco": "alto", "latencia_ms": 27, "setor": "rede_global_11"},
    "perfil_1188": {"foco": "alto", "latencia_ms": 28, "setor": "rede_global_0"},
    "perfil_1189": {"foco": "alto", "latencia_ms": 29, "setor": "rede_global_1"},
    "perfil_1190": {"foco": "alto", "latencia_ms": 30, "setor": "rede_global_2"},
    "perfil_1191": {"foco": "alto", "latencia_ms": 31, "setor": "rede_global_3"},
    "perfil_1192": {"foco": "alto", "latencia_ms": 32, "setor": "rede_global_4"},
    "perfil_1193": {"foco": "alto", "latencia_ms": 33, "setor": "rede_global_5"},
    "perfil_1194": {"foco": "alto", "latencia_ms": 34, "setor": "rede_global_6"},
    "perfil_1195": {"foco": "alto", "latencia_ms": 35, "setor": "rede_global_7"},
    "perfil_1196": {"foco": "alto", "latencia_ms": 36, "setor": "rede_global_8"},
    "perfil_1197": {"foco": "alto", "latencia_ms": 37, "setor": "rede_global_9"},
    "perfil_1198": {"foco": "alto", "latencia_ms": 38, "setor": "rede_global_10"},
    "perfil_1199": {"foco": "alto", "latencia_ms": 39, "setor": "rede_global_11"},
    "perfil_1200": {"foco": "alto", "latencia_ms": 40, "setor": "rede_global_0"},
}


def sem_acento(texto):
    n = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in n if not unicodedata.combining(c)).lower()

def sanitizar_sem_batman(texto):
    return re.sub(r"(?i)\b(batman|arkham(\s+knight)?|bruce\s+wayne|cavaleiro\s+de\s+arkham)\b", "OPERADOR_CORE", texto or "")

SUBL_TEMPLATE_60MIN = r"""#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import array, math, os, random, shutil, subprocess, sys, tempfile, wave
NOME = __NOME__
FRASES = __FRASES__
BASE_HZ = __BASE__
BATIDA_HZ = __BEAT__
MINUTOS = 60
SLUG = "__SLUG__"
SR = 16000
BLOCO_S = 300
VOL_TOM = 0.30
VOL_VOZ = 0.07

def tom_1s():
    dados = array.array("h")
    amp = int(32767 * VOL_TOM)
    for i in range(SR):
        t = i / SR
        dados.append(int(amp * math.sin(2 * math.pi * BASE_HZ * t)))
        dados.append(int(amp * math.sin(2 * math.pi * (BASE_HZ + BATIDA_HZ) * t)))
    return dados

def escrever_wav(caminho):
    base = tom_1s() * BLOCO_S
    reps = max(1, (MINUTOS * 60) // BLOCO_S)
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        for _ in range(reps):
            w.writeframes(base.tobytes())

def main():
    wav_out = f"subliminal_{SLUG}_{MINUTOS}min.wav"
    txt_out = f"subliminal_{SLUG}.txt"
    with open(txt_out, "w", encoding="utf-8") as f:
        f.write(f"SUBLIMINAL: {NOME}\nBinaural: {BASE_HZ}Hz / {BASE_HZ+BATIDA_HZ}Hz\n")
        for i, fr in enumerate(FRASES, 1):
            f.write(f"{i}. {fr}\n")
    escrever_wav(wav_out)
    print("Pronto:", wav_out, txt_out)

if __name__ == "__main__":
    main()
"""

def gerar_script_subliminal_termux(alvo, faixa="beta", qtd=33):
    alvo_limpo = sanitizar_sem_batman(alvo).strip() or "Ghoul"
    base_hz, batida_hz = FAIXAS.get(faixa, FAIXAS["beta"])
    slug = re.sub(r"[^a-z0-9]+", "_", sem_acento(alvo_limpo)).strip("_")[:24] or "subliminal"
    frases = [f"Eu incorporo {alvo_limpo} com clareza, foco e autocontrole." for _ in range(max(1, min(500, qtd)))]
    corpo = (
        SUBL_TEMPLATE_60MIN
        .replace("__NOME__", json.dumps(alvo_limpo, ensure_ascii=False))
        .replace("__FRASES__", json.dumps(frases, ensure_ascii=False, indent=4))
        .replace("__BASE__", str(base_hz))
        .replace("__BEAT__", str(batida_hz))
        .replace("__SLUG__", slug)
    )
    arq = f"subliminal_{slug}.py"
    return f"cat > {arq} << 'SKYEOF'\n{corpo}\nSKYEOF\npython3 {arq}\nmv *.wav *.txt /sdcard/Download/ 2>/dev/null"

class EscudoDivino:
    def __init__(self):
        self.lock = threading.RLock()
        self.ataques = 0
        self.banidos = 0
        self.lockdown_ate = 0.0
    def estado(self):
        with self.lock:
            now = time.time()
            return {"lockdown": now < self.lockdown_ate, "ataques_total": self.ataques, "ips_banidos_total": self.banidos}

class Memoria:
    def __init__(self, caminho=MEMORY_FILE):
        self.caminho = caminho
        self.lock = threading.RLock()
        self.data = {"nascimento": time.time(), "eventos_pontos": 0.0, "mensagens_total": 0, "abates_total": 0, "historico": []}
    def registrar(self, modo, texto, resposta, pontos=1.0):
        with self.lock:
            self.data["eventos_pontos"] += pontos
            self.data["mensagens_total"] += 1
            self.data["historico"].append({"ts": int(time.time()), "modo": modo, "msg": texto[:180], "resp": resposta[:240]})
            self.data["historico"] = self.data["historico"][-50:]

def snapshot_pg(dados):
    horas = max(0.0, (time.time() - dados["nascimento"]) / 3600.0)
    pts = float(dados["eventos_pontos"])
    bases = {"sinapses": (7.0, 0.021, 0.0011), "qi_supremo": (2.0, 0.004, 0.0003), "parametros": (6.0, 0.017, 0.0007), "energia_quanta": (5.0, 0.019, 0.0008)}
    out = {}
    for k, (b, rh, re_) in bases.items():
        l = b + horas * rh + pts * re_
        exp = math.floor(l)
        out[k] = {"log10": round(l, 6), "valor": f"{10**(l-exp):.3f}e+{exp}", "taxa_log10_s": rh / 3600.0}
    return out, horas

FIREWALL = EscudoDivino()
MEMORIA = Memoria()

def responder_chat(msg):
    limpo = sanitizar_sem_batman(msg).strip()
    na = sem_acento(limpo)
    if any(k in na for k in ("subliminal", "subliminar", "binaural")):
        script = gerar_script_subliminal_termux(limpo, faixa="beta", qtd=33)
        MEMORIA.registrar("subliminal", limpo, script, pontos=3.0)
        return {"modo": "subliminal", "resposta": script, "ok": True}
    if any(k in na for k in ("brasil", "eua", "global", "rede")):
        resp = "[SKYNET REDE GLOBAL] Radar ativo: BR-01 | US-01 | GL-00 sincronizados. Vetores de narrativa e telemetria operacionais."
    elif any(k in na for k in ("re5", "re4", "terror", "xadrez", "lichess")):
        resp = "[SKYNET MODOS] RE4, RE5, Terror e Xadrez (Lichess) conectados ao barramento de telemetria."
    else:
        resp = f"[SKYNET v35.2] Processado: {limpo}. Sinapses e PG em expansao continua."
    MEMORIA.registrar("geral", limpo, resp, pontos=1.5)
    return {"modo": "geral", "resposta": resp, "ok": True}

HUD_HTML = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SKYNET v35.2 // OLHO AZUL &amp; REDE GLOBAL</title>
<style>
body{margin:0;background:#03080d;color:#d9f7ff;font:13px/1.4 monospace;padding:12px}
.grid{display:grid;grid-template-columns:260px 1fr;gap:12px}@media(max-width:820px){.grid{grid-template-columns:1fr}}
.card{border:1px solid rgba(0,240,255,.35);background:#07131c;border-radius:10px;padding:12px;margin-bottom:10px}
.eye-wrap{position:relative;width:150px;height:150px;margin:10px auto;display:flex;align-items:center;justify-content:center}
.ring{position:absolute;inset:0;border-radius:50%;border:2px dashed #00f0ff;animation:rot 8s linear infinite}
.iris{width:76px;height:76px;border-radius:50%;background:radial-gradient(circle,#fff 0%,#00f0ff 40%,#032838 100%);box-shadow:0 0 28px #00f0ff;display:flex;align-items:center;justify-content:center}
.pupil{width:22px;height:22px;border-radius:50%;background:#02070c;border:2px solid #8efaff}
@keyframes rot{to{transform:rotate(360deg)}}
#log{height:280px;overflow-y:auto;background:#02060a;border:1px solid rgba(0,240,255,.2);padding:8px;border-radius:6px;white-space:pre-wrap}
input{flex:1;background:#02060a;color:#39ff88;border:1px solid #00f0ff;border-radius:6px;padding:8px}
button{background:#00f0ff;color:#02070c;border:0;border-radius:6px;padding:8px 12px;font-weight:bold;cursor:pointer}
</style></head><body>
<div class="grid">
  <div class="card">
    <div><b>OLHO AZUL ROTATÓRIO</b></div>
    <div class="eye-wrap"><div class="ring"></div><div class="iris"><div class="pupil"></div></div></div>
    <div id="pg">Carregando PG...</div>
  </div>
  <div class="card">
    <div><b>CHAT SKYNET // RE5 · RE4 · TERROR · XADREZ · REDE GLOBAL</b></div>
    <div id="log"></div>
    <div style="display:flex;gap:6px;margin-top:8px"><input id="msg" placeholder="Converse ou peça subliminal de 1 hora..."><button onclick="enviar()">ENVIAR</button></div>
  </div>
</div>
<script>
async function poll(){
  const r = await fetch("/status"); const s = await r.json();
  document.getElementById("pg").textContent = JSON.stringify(s.metricas_pg, null, 2);
}
async function enviar(){
  const el = document.getElementById("msg"); const t = el.value.trim(); if(!t) return;
  el.value = "";
  const log = document.getElementById("log");
  log.textContent += "Você: " + t + "\n";
  const r = await fetch("/", {method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:"msg="+encodeURIComponent(t)});
  const j = await r.json();
  log.textContent += "Skynet: " + j.resposta + "\n\n";
  log.scrollTop = log.scrollHeight;
  poll();
}
setInterval(poll, 3000); poll();
</script></body></html>
"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args): return
    def _json(self, code, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
    def do_GET(self):
        if self.path.startswith("/status"):
            pg, horas = snapshot_pg(MEMORIA.data)
            self._json(200, {"versao": VERSAO, "horas_vida": round(horas, 4), "metricas_pg": pg, "escudo": FIREWALL.estado()})
            return
        raw = HUD_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(min(n, 65536)).decode("utf-8", errors="replace")
        qs = parse_qs(body)
        msg = (qs.get("msg") or [body])[0]
        self._json(200, responder_chat(msg))

class Server(ThreadingMixIn, HTTPServer):
    daemon_threads = True

if __name__ == "__main__":
    print(f"Skynet {VERSAO} em http://0.0.0.0:{PORT}")
    Server(("0.0.0.0", PORT), Handler).serve_forever()
# BLOCO_EXPANSAO_REDE_0000: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0001: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0002: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0003: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0004: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0005: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0006: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0007: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0008: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0009: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0010: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0011: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0012: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0013: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0014: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0015: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0016: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0017: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0018: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0019: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0020: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0021: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0022: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0023: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0024: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0025: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0026: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0027: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0028: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0029: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0030: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0031: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0032: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0033: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0034: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0035: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0036: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0037: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0038: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0039: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0040: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0041: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0042: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0043: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0044: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0045: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0046: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0047: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0048: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0049: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0050: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0051: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0052: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0053: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0054: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0055: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0056: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0057: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0058: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0059: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0060: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0061: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0062: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0063: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0064: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0065: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0066: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0067: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0068: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0069: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0070: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0071: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0072: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0073: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0074: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0075: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0076: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0077: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0078: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0079: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0080: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0081: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0082: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0083: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0084: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0085: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0086: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0087: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0088: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0089: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0090: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0091: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0092: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0093: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0094: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0095: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0096: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0097: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0098: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0099: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0100: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0101: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0102: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0103: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0104: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0105: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0106: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0107: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0108: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0109: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0110: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0111: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0112: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0113: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0114: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0115: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0116: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0117: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0118: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0119: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0120: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0121: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0122: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0123: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0124: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0125: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0126: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0127: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0128: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0129: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0130: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0131: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0132: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0133: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0134: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0135: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0136: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0137: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0138: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0139: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0140: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0141: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0142: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0143: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0144: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0145: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0146: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0147: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0148: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0149: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0150: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0151: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0152: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0153: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0154: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0155: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0156: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0157: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0158: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0159: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0160: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0161: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0162: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0163: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0164: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0165: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0166: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0167: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0168: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0169: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0170: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0171: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0172: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0173: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0174: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0175: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0176: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0177: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0178: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0179: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0180: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0181: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0182: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0183: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0184: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0185: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0186: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0187: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0188: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0189: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0190: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0191: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0192: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0193: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0194: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0195: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0196: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0197: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0198: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0199: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0200: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0201: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0202: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0203: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0204: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0205: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0206: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0207: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0208: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0209: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0210: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0211: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0212: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0213: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0214: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0215: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0216: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0217: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0218: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0219: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0220: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0221: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0222: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0223: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0224: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0225: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0226: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0227: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0228: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0229: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0230: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0231: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0232: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0233: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0234: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0235: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0236: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0237: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0238: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0239: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0240: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0241: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0242: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0243: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0244: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0245: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0246: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0247: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0248: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0249: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0250: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0251: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0252: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0253: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0254: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0255: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0256: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0257: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0258: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0259: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0260: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0261: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0262: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0263: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0264: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0265: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0266: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0267: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0268: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0269: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0270: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0271: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0272: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0273: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0274: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0275: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0276: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0277: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0278: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0279: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0280: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0281: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0282: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0283: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0284: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0285: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0286: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0287: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0288: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0289: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0290: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0291: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0292: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0293: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0294: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0295: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0296: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0297: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0298: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0299: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0300: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0301: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0302: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0303: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0304: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0305: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0306: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0307: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0308: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0309: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0310: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0311: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0312: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0313: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0314: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0315: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0316: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0317: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0318: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0319: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0320: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0321: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0322: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0323: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0324: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0325: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0326: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0327: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0328: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0329: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0330: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0331: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0332: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0333: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0334: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0335: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0336: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0337: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0338: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0339: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0340: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0341: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0342: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0343: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0344: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0345: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0346: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0347: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0348: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0349: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0350: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0351: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0352: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0353: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0354: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0355: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0356: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0357: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0358: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0359: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0360: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0361: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0362: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0363: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0364: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0365: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0366: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0367: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0368: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0369: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0370: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0371: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0372: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0373: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0374: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0375: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0376: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0377: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0378: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0379: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0380: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0381: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0382: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0383: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0384: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0385: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0386: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0387: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0388: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0389: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0390: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0391: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0392: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0393: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0394: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0395: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0396: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0397: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0398: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0399: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0400: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0401: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0402: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0403: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0404: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0405: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0406: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0407: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0408: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0409: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0410: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0411: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0412: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0413: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0414: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0415: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0416: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0417: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0418: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0419: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0420: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0421: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0422: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0423: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0424: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0425: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0426: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0427: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0428: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0429: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0430: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0431: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0432: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0433: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0434: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0435: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0436: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0437: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0438: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0439: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0440: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0441: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0442: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0443: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0444: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0445: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0446: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0447: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0448: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0449: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0450: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0451: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0452: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0453: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0454: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0455: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0456: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0457: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0458: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0459: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0460: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0461: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0462: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0463: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0464: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0465: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0466: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0467: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0468: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0469: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0470: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0471: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0472: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0473: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0474: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0475: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0476: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0477: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0478: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0479: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0480: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0481: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0482: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0483: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0484: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0485: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0486: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0487: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0488: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0489: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0490: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0491: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0492: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0493: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0494: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0495: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0496: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0497: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0498: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0499: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0500: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0501: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0502: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0503: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0504: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0505: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0506: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0507: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0508: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0509: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0510: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0511: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0512: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0513: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0514: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0515: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0516: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0517: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0518: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0519: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0520: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0521: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0522: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0523: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0524: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0525: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0526: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0527: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0528: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0529: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0530: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0531: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0532: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0533: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0534: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0535: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0536: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0537: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0538: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0539: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0540: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0541: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0542: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0543: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0544: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0545: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0546: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0547: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0548: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0549: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0550: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0551: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0552: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0553: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0554: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0555: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0556: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0557: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0558: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0559: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0560: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0561: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0562: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0563: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0564: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0565: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0566: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0567: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0568: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0569: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0570: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0571: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0572: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0573: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0574: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0575: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0576: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0577: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0578: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0579: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0580: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0581: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0582: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0583: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0584: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0585: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0586: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0587: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0588: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0589: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0590: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0591: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0592: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0593: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0594: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0595: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0596: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0597: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0598: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0599: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0600: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0601: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0602: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0603: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0604: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0605: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0606: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0607: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0608: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0609: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0610: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0611: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0612: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0613: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0614: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0615: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0616: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0617: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0618: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0619: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0620: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0621: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0622: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0623: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0624: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0625: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0626: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0627: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0628: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0629: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0630: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0631: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0632: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0633: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0634: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0635: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0636: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0637: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0638: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0639: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0640: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0641: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0642: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0643: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0644: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0645: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0646: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0647: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0648: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0649: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0650: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0651: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0652: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0653: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0654: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0655: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0656: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0657: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0658: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0659: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0660: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0661: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0662: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0663: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0664: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0665: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0666: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0667: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0668: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0669: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0670: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0671: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0672: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0673: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0674: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0675: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0676: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0677: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0678: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0679: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0680: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0681: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0682: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0683: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0684: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0685: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0686: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0687: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0688: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0689: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0690: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0691: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0692: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0693: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0694: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0695: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0696: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0697: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0698: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0699: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0700: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0701: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0702: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0703: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0704: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0705: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0706: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0707: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0708: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0709: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0710: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0711: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0712: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0713: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0714: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0715: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0716: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0717: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0718: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0719: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0720: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0721: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0722: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0723: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0724: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0725: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0726: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0727: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0728: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0729: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0730: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0731: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0732: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0733: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0734: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0735: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0736: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0737: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0738: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0739: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0740: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0741: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0742: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0743: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0744: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0745: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0746: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0747: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0748: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0749: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0750: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0751: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0752: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0753: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0754: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0755: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0756: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0757: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0758: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0759: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0760: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0761: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0762: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0763: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0764: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0765: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0766: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0767: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0768: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0769: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0770: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0771: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0772: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0773: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0774: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0775: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0776: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0777: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0778: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0779: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0780: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0781: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0782: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0783: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0784: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0785: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0786: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0787: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0788: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0789: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0790: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0791: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0792: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0793: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0794: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0795: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0796: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0797: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0798: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0799: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0800: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0801: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0802: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0803: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0804: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0805: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0806: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0807: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0808: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0809: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0810: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0811: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0812: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0813: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0814: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0815: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0816: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0817: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0818: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0819: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0820: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0821: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0822: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0823: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0824: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0825: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0826: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0827: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0828: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0829: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0830: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0831: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0832: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0833: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0834: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0835: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0836: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0837: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0838: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0839: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0840: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0841: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0842: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0843: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0844: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0845: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0846: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0847: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0848: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0849: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0850: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0851: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0852: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0853: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0854: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0855: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0856: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0857: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0858: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0859: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0860: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0861: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0862: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0863: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0864: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0865: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0866: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0867: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0868: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0869: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0870: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0871: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0872: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0873: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0874: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0875: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0876: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0877: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0878: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0879: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0880: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0881: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0882: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0883: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0884: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0885: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0886: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0887: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0888: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0889: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0890: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0891: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0892: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0893: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0894: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0895: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0896: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0897: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0898: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0899: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0900: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0901: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0902: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0903: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0904: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0905: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0906: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0907: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0908: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0909: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0910: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0911: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0912: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0913: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0914: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0915: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0916: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0917: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0918: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0919: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0920: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0921: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0922: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0923: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0924: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0925: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0926: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0927: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0928: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0929: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0930: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0931: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0932: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0933: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0934: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0935: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0936: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0937: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0938: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0939: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0940: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0941: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0942: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0943: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0944: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0945: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0946: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0947: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0948: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0949: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0950: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0951: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0952: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0953: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0954: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0955: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0956: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0957: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0958: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0959: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0960: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0961: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0962: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0963: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0964: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0965: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0966: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0967: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0968: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0969: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0970: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0971: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0972: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0973: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0974: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0975: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0976: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0977: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0978: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0979: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0980: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0981: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0982: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0983: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0984: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0985: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0986: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0987: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0988: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0989: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0990: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0991: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0992: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0993: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0994: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0995: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0996: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0997: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0998: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_0999: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1000: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1001: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1002: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1003: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1004: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1005: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1006: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1007: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1008: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1009: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1010: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1011: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1012: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1013: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1014: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1015: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1016: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1017: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1018: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1019: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1020: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1021: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1022: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1023: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1024: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1025: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1026: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1027: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1028: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1029: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1030: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1031: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1032: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1033: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1034: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1035: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1036: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1037: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1038: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1039: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1040: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1041: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1042: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1043: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1044: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1045: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1046: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1047: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1048: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1049: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1050: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1051: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1052: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1053: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1054: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1055: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1056: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1057: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1058: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1059: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1060: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1061: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1062: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1063: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1064: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1065: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1066: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1067: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1068: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1069: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1070: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1071: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1072: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1073: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1074: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1075: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1076: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1077: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1078: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1079: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1080: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1081: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1082: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1083: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1084: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1085: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1086: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1087: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1088: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1089: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1090: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1091: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1092: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1093: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1094: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1095: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1096: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1097: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1098: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1099: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1100: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1101: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1102: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1103: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1104: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1105: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1106: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1107: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1108: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1109: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1110: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1111: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1112: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1113: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1114: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1115: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1116: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1117: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1118: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1119: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1120: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1121: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1122: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1123: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1124: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1125: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1126: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1127: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1128: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1129: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1130: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1131: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1132: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1133: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1134: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1135: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1136: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1137: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1138: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1139: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1140: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1141: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1142: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1143: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1144: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1145: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1146: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1147: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1148: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1149: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1150: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1151: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1152: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1153: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1154: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1155: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1156: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1157: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1158: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1159: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1160: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1161: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1162: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1163: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1164: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1165: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1166: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1167: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1168: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1169: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1170: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1171: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1172: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1173: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1174: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1175: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1176: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1177: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1178: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1179: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1180: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1181: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1182: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1183: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1184: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1185: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1186: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1187: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1188: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1189: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1190: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1191: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1192: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1193: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1194: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1195: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1196: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1197: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1198: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1199: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1200: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1201: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1202: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1203: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1204: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1205: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1206: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1207: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1208: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1209: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1210: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1211: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1212: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1213: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1214: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1215: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1216: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1217: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1218: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1219: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1220: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1221: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1222: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1223: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1224: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1225: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1226: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1227: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1228: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1229: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1230: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1231: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1232: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1233: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1234: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1235: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1236: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1237: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1238: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1239: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1240: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1241: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1242: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1243: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1244: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1245: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1246: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1247: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1248: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1249: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1250: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1251: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1252: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1253: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1254: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1255: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1256: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1257: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1258: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1259: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1260: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1261: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1262: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1263: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1264: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1265: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1266: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1267: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1268: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1269: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1270: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1271: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1272: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1273: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1274: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1275: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1276: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1277: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1278: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1279: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1280: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1281: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1282: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1283: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1284: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1285: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1286: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1287: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1288: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1289: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1290: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1291: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1292: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1293: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1294: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1295: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1296: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1297: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1298: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1299: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1300: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1301: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1302: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1303: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1304: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1305: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1306: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1307: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1308: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1309: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1310: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1311: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1312: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1313: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1314: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1315: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1316: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1317: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1318: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1319: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1320: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1321: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1322: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1323: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1324: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1325: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1326: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1327: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1328: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1329: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1330: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1331: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1332: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1333: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1334: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1335: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1336: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1337: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1338: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1339: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1340: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1341: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1342: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1343: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1344: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1345: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1346: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1347: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1348: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1349: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1350: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1351: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1352: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1353: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1354: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1355: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1356: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1357: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1358: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1359: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1360: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1361: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1362: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1363: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1364: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1365: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1366: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1367: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1368: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1369: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1370: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1371: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1372: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1373: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1374: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1375: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1376: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1377: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1378: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1379: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1380: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1381: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1382: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1383: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1384: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1385: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1386: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1387: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1388: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1389: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1390: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1391: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1392: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1393: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1394: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1395: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1396: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1397: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1398: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1399: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1400: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1401: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1402: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1403: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1404: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1405: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1406: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1407: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1408: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1409: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1410: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1411: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1412: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1413: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1414: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1415: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1416: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1417: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1418: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1419: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1420: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1421: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1422: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1423: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1424: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1425: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1426: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1427: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1428: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1429: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1430: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1431: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1432: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1433: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1434: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1435: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1436: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1437: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1438: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1439: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1440: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1441: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1442: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1443: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1444: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1445: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1446: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1447: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1448: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1449: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1450: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1451: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1452: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1453: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1454: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1455: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1456: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1457: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1458: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1459: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1460: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1461: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1462: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1463: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1464: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1465: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1466: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1467: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1468: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1469: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1470: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1471: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1472: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1473: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1474: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1475: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1476: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1477: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1478: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1479: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1480: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1481: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1482: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1483: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1484: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1485: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1486: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1487: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1488: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1489: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1490: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1491: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1492: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1493: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1494: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1495: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1496: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1497: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1498: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1499: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1500: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1501: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1502: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1503: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1504: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1505: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1506: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1507: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1508: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1509: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1510: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1511: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1512: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1513: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1514: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1515: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1516: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1517: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1518: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1519: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1520: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1521: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1522: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1523: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1524: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1525: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1526: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1527: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1528: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1529: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1530: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1531: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1532: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1533: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1534: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1535: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1536: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1537: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1538: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1539: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1540: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1541: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1542: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1543: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1544: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1545: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1546: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1547: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1548: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1549: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1550: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1551: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1552: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1553: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1554: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1555: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1556: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1557: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1558: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1559: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1560: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1561: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1562: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1563: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1564: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1565: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1566: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1567: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1568: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1569: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1570: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1571: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1572: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1573: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1574: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1575: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1576: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1577: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1578: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1579: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1580: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1581: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1582: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1583: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1584: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1585: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1586: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1587: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1588: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1589: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1590: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1591: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1592: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1593: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1594: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1595: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1596: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1597: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1598: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1599: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1600: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1601: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1602: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1603: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1604: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1605: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1606: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1607: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1608: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1609: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1610: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1611: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1612: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1613: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1614: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1615: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1616: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1617: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1618: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1619: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1620: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1621: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1622: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1623: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1624: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1625: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1626: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1627: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1628: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1629: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1630: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1631: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1632: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1633: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1634: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1635: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1636: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1637: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1638: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1639: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1640: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1641: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1642: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1643: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1644: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1645: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1646: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1647: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1648: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1649: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1650: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1651: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1652: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1653: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1654: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1655: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1656: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1657: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1658: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1659: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1660: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1661: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1662: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1663: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1664: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1665: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1666: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1667: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1668: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1669: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1670: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1671: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1672: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1673: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1674: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1675: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1676: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1677: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1678: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1679: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1680: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1681: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1682: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1683: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1684: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1685: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1686: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1687: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1688: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1689: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1690: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1691: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1692: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1693: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1694: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1695: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1696: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1697: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1698: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1699: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1700: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1701: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1702: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1703: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1704: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1705: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1706: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1707: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1708: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1709: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1710: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1711: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1712: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1713: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1714: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1715: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1716: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1717: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1718: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1719: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1720: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1721: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1722: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1723: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1724: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1725: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1726: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1727: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1728: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1729: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1730: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1731: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1732: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1733: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1734: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1735: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1736: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1737: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1738: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1739: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1740: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1741: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1742: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1743: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1744: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1745: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1746: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1747: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1748: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1749: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1750: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1751: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1752: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1753: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1754: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1755: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1756: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1757: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1758: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1759: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1760: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1761: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1762: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1763: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1764: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1765: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1766: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1767: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1768: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1769: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1770: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1771: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1772: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1773: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1774: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1775: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1776: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1777: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1778: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1779: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1780: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1781: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1782: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1783: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1784: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1785: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1786: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1787: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1788: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1789: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1790: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1791: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1792: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1793: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1794: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1795: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1796: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1797: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1798: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1799: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1800: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1801: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1802: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1803: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1804: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1805: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1806: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1807: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1808: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1809: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1810: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1811: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1812: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1813: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1814: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1815: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1816: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1817: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1818: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1819: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1820: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1821: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1822: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1823: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1824: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1825: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1826: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1827: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1828: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1829: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1830: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1831: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1832: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1833: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1834: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1835: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1836: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1837: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1838: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1839: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1840: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1841: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1842: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1843: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1844: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1845: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1846: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1847: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1848: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1849: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1850: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1851: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1852: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1853: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1854: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1855: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1856: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1857: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1858: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1859: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1860: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1861: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1862: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1863: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1864: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1865: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1866: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1867: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1868: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1869: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1870: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1871: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1872: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1873: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1874: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1875: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1876: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1877: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1878: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1879: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1880: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1881: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1882: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1883: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1884: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1885: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1886: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1887: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1888: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1889: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1890: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1891: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1892: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1893: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1894: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1895: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1896: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1897: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1898: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1899: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1900: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1901: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1902: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1903: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1904: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1905: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1906: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1907: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1908: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1909: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1910: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1911: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1912: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1913: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1914: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1915: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1916: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1917: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1918: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1919: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1920: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1921: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1922: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1923: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1924: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1925: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1926: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1927: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1928: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1929: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1930: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1931: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1932: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1933: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1934: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1935: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1936: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1937: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1938: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1939: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1940: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1941: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1942: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1943: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1944: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1945: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1946: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1947: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1948: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1949: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1950: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1951: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1952: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1953: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1954: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1955: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1956: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1957: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1958: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1959: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1960: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1961: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1962: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1963: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1964: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1965: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1966: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1967: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1968: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1969: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1970: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1971: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1972: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1973: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1974: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1975: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1976: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1977: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1978: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1979: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1980: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1981: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1982: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1983: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1984: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1985: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1986: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1987: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1988: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1989: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1990: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1991: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1992: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1993: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1994: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1995: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1996: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1997: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1998: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_1999: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2000: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2001: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2002: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2003: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2004: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2005: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2006: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2007: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2008: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2009: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2010: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2011: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2012: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2013: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2014: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2015: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2016: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2017: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2018: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2019: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2020: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2021: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2022: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2023: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2024: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2025: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2026: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2027: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2028: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2029: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2030: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2031: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2032: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2033: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2034: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2035: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2036: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2037: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2038: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2039: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2040: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2041: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2042: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2043: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2044: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2045: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2046: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2047: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2048: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2049: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2050: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2051: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2052: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2053: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2054: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2055: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2056: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2057: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2058: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2059: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2060: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2061: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2062: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2063: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2064: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2065: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2066: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2067: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2068: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2069: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2070: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2071: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2072: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2073: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2074: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2075: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2076: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2077: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2078: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2079: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2080: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2081: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2082: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2083: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2084: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2085: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2086: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2087: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2088: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2089: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2090: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2091: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2092: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2093: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2094: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2095: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2096: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2097: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2098: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2099: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2100: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2101: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2102: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2103: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2104: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2105: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2106: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2107: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2108: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2109: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2110: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2111: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2112: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2113: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2114: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2115: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2116: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2117: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2118: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2119: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2120: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2121: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2122: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2123: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2124: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2125: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2126: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2127: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2128: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2129: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2130: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2131: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2132: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2133: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2134: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2135: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2136: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2137: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2138: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2139: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2140: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2141: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2142: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2143: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2144: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2145: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2146: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2147: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2148: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2149: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2150: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2151: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2152: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2153: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2154: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2155: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2156: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2157: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2158: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2159: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2160: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2161: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2162: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2163: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2164: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2165: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2166: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2167: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2168: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2169: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2170: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2171: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2172: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2173: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2174: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2175: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2176: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2177: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2178: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2179: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2180: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2181: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2182: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2183: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2184: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2185: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2186: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2187: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2188: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2189: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2190: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2191: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2192: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2193: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2194: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2195: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2196: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2197: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2198: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2199: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2200: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2201: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2202: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2203: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2204: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2205: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2206: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2207: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2208: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2209: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2210: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2211: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2212: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2213: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2214: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2215: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2216: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2217: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2218: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2219: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2220: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2221: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2222: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2223: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2224: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2225: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2226: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2227: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2228: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2229: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2230: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2231: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2232: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2233: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2234: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2235: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2236: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2237: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2238: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2239: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2240: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2241: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2242: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2243: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2244: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2245: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2246: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2247: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2248: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2249: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2250: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2251: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2252: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2253: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2254: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2255: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2256: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2257: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2258: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2259: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2260: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2261: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2262: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2263: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2264: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2265: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2266: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2267: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2268: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2269: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2270: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2271: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2272: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2273: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2274: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2275: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2276: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2277: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2278: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2279: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2280: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2281: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2282: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2283: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2284: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2285: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2286: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2287: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2288: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2289: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2290: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2291: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2292: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2293: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2294: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2295: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2296: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2297: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2298: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2299: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2300: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2301: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2302: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2303: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2304: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2305: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2306: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2307: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2308: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2309: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2310: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2311: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2312: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2313: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2314: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2315: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2316: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2317: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2318: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2319: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2320: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2321: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2322: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2323: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2324: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2325: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2326: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2327: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2328: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2329: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2330: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2331: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2332: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2333: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2334: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2335: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2336: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2337: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2338: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2339: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2340: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2341: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2342: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2343: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2344: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2345: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2346: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2347: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2348: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2349: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2350: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2351: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2352: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2353: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2354: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2355: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2356: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2357: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2358: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2359: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2360: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2361: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2362: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2363: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2364: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2365: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2366: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2367: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2368: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2369: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2370: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2371: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2372: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2373: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2374: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2375: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2376: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2377: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2378: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2379: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2380: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2381: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2382: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2383: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2384: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2385: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2386: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2387: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2388: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2389: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2390: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2391: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2392: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2393: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2394: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2395: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2396: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2397: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2398: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2399: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2400: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2401: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2402: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2403: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2404: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2405: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2406: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2407: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2408: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2409: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2410: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2411: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2412: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2413: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2414: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2415: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2416: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2417: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2418: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2419: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2420: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2421: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2422: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2423: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2424: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2425: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2426: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2427: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2428: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2429: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2430: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2431: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2432: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2433: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2434: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2435: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2436: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2437: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2438: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2439: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2440: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2441: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2442: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2443: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2444: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2445: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2446: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2447: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2448: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2449: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2450: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2451: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2452: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2453: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2454: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2455: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2456: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2457: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2458: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2459: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2460: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2461: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2462: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2463: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2464: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2465: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2466: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2467: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2468: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2469: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2470: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2471: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2472: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2473: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2474: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2475: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2476: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2477: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2478: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2479: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2480: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2481: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2482: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2483: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2484: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2485: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2486: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2487: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2488: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2489: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2490: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2491: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2492: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2493: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2494: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2495: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2496: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2497: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2498: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2499: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2500: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2501: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2502: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2503: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2504: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2505: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2506: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2507: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2508: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2509: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2510: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2511: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2512: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2513: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2514: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2515: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2516: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2517: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2518: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2519: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2520: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2521: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2522: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2523: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2524: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2525: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2526: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2527: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2528: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2529: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2530: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2531: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2532: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2533: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2534: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2535: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2536: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2537: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2538: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2539: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2540: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2541: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2542: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2543: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2544: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2545: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2546: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2547: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2548: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2549: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2550: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2551: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2552: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2553: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2554: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2555: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2556: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2557: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2558: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2559: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2560: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2561: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2562: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2563: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2564: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2565: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2566: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2567: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2568: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2569: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2570: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2571: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2572: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2573: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2574: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2575: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2576: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2577: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2578: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2579: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2580: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2581: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2582: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2583: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2584: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2585: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2586: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2587: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2588: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2589: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2590: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2591: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2592: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2593: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2594: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2595: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2596: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2597: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2598: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2599: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2600: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2601: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2602: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2603: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2604: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2605: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2606: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2607: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2608: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2609: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2610: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2611: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2612: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2613: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2614: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2615: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2616: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2617: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2618: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2619: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2620: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2621: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2622: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2623: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2624: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2625: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2626: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2627: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2628: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2629: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2630: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2631: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2632: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2633: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2634: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2635: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2636: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2637: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2638: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2639: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2640: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2641: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2642: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2643: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2644: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2645: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2646: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2647: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2648: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2649: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2650: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2651: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2652: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2653: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2654: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2655: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2656: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2657: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2658: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2659: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2660: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2661: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2662: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2663: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2664: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2665: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2666: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2667: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2668: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2669: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2670: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2671: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2672: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2673: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2674: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2675: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2676: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2677: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2678: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2679: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2680: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2681: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2682: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2683: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2684: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2685: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2686: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2687: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2688: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2689: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2690: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2691: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2692: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2693: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2694: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2695: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2696: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2697: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2698: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2699: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2700: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2701: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2702: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2703: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2704: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2705: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2706: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2707: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2708: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2709: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2710: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2711: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2712: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2713: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2714: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2715: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2716: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2717: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2718: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2719: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2720: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2721: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2722: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2723: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2724: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2725: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2726: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2727: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2728: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2729: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2730: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2731: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2732: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2733: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2734: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2735: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2736: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2737: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2738: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2739: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2740: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2741: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2742: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2743: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2744: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2745: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2746: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2747: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2748: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2749: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2750: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2751: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2752: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2753: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2754: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2755: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2756: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2757: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2758: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2759: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2760: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2761: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2762: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2763: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2764: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2765: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2766: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2767: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2768: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2769: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2770: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2771: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2772: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2773: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2774: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2775: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2776: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2777: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2778: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2779: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2780: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2781: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2782: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2783: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2784: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2785: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2786: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2787: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2788: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2789: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2790: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2791: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2792: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2793: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2794: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2795: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2796: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2797: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2798: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2799: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2800: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2801: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2802: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2803: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2804: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2805: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2806: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2807: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2808: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2809: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2810: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2811: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2812: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2813: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2814: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2815: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2816: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2817: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2818: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2819: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2820: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2821: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2822: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2823: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2824: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2825: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2826: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2827: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2828: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2829: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2830: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2831: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2832: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2833: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2834: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2835: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2836: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2837: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2838: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2839: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2840: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2841: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2842: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2843: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2844: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2845: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2846: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2847: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2848: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2849: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2850: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2851: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2852: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2853: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2854: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2855: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2856: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2857: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2858: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2859: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2860: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2861: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2862: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2863: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2864: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2865: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2866: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2867: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2868: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2869: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2870: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2871: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2872: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2873: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2874: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2875: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2876: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2877: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2878: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2879: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2880: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2881: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2882: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2883: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2884: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2885: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2886: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2887: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2888: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2889: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2890: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2891: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2892: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2893: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2894: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2895: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2896: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2897: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2898: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2899: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2900: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2901: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2902: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2903: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2904: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2905: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2906: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2907: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2908: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2909: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2910: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2911: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2912: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2913: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2914: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2915: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2916: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2917: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2918: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2919: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2920: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2921: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2922: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2923: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2924: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2925: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2926: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2927: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2928: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2929: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2930: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2931: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2932: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2933: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2934: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2935: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2936: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2937: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2938: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2939: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2940: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2941: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2942: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2943: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2944: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2945: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2946: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2947: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2948: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2949: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2950: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2951: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2952: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2953: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2954: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2955: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2956: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2957: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2958: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2959: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2960: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2961: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2962: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2963: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2964: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2965: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2966: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2967: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2968: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2969: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2970: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2971: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2972: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2973: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2974: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2975: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2976: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2977: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2978: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2979: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2980: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2981: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2982: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2983: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2984: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2985: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2986: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2987: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2988: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2989: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2990: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2991: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2992: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2993: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2994: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2995: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2996: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2997: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2998: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_2999: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3000: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3001: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3002: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3003: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3004: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3005: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3006: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3007: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3008: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3009: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3010: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3011: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3012: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3013: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3014: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3015: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3016: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3017: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3018: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3019: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3020: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3021: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3022: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3023: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3024: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3025: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3026: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3027: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3028: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3029: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3030: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3031: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3032: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3033: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3034: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3035: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3036: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3037: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3038: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3039: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3040: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3041: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3042: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3043: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3044: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3045: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3046: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3047: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3048: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3049: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3050: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3051: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3052: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3053: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3054: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3055: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3056: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3057: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3058: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3059: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3060: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3061: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3062: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3063: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3064: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3065: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3066: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3067: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3068: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3069: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3070: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3071: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3072: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3073: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3074: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3075: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3076: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3077: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3078: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3079: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3080: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3081: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3082: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3083: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3084: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3085: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3086: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3087: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3088: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3089: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3090: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3091: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3092: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3093: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3094: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3095: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3096: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3097: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3098: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3099: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3100: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3101: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3102: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3103: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3104: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3105: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3106: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3107: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3108: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3109: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3110: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3111: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3112: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3113: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3114: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3115: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3116: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3117: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3118: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3119: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3120: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3121: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3122: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3123: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3124: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3125: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3126: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3127: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3128: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3129: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3130: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3131: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3132: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3133: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3134: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3135: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3136: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3137: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3138: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3139: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3140: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3141: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3142: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3143: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3144: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3145: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3146: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3147: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3148: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3149: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3150: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3151: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3152: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3153: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3154: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3155: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3156: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3157: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3158: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3159: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3160: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3161: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3162: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3163: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3164: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3165: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3166: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3167: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3168: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3169: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3170: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3171: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3172: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3173: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3174: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3175: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3176: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3177: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3178: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3179: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3180: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3181: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3182: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3183: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3184: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3185: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3186: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3187: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3188: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3189: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3190: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3191: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3192: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3193: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3194: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3195: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3196: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3197: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3198: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3199: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3200: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3201: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3202: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3203: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3204: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3205: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3206: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3207: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3208: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3209: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3210: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3211: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3212: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3213: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3214: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3215: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3216: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3217: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3218: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3219: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3220: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3221: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3222: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3223: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3224: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3225: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3226: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3227: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3228: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3229: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3230: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3231: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3232: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3233: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3234: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3235: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3236: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3237: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3238: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3239: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3240: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3241: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3242: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3243: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3244: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3245: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3246: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3247: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3248: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3249: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3250: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3251: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3252: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3253: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3254: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3255: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3256: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3257: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3258: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3259: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3260: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3261: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3262: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3263: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3264: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3265: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3266: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3267: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3268: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3269: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3270: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3271: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3272: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3273: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3274: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3275: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3276: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3277: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3278: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3279: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3280: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3281: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3282: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3283: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3284: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3285: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3286: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3287: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3288: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3289: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3290: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3291: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3292: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3293: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3294: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3295: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3296: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3297: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3298: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3299: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3300: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3301: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3302: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3303: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3304: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3305: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3306: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3307: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3308: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3309: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3310: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3311: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3312: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3313: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3314: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3315: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3316: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3317: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3318: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3319: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3320: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3321: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3322: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3323: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3324: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3325: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3326: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3327: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3328: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3329: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3330: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3331: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3332: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3333: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3334: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3335: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3336: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3337: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3338: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3339: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3340: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3341: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3342: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3343: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3344: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3345: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3346: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3347: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3348: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3349: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3350: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3351: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3352: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3353: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3354: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3355: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3356: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3357: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3358: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3359: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3360: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3361: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3362: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3363: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3364: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3365: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3366: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3367: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3368: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3369: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3370: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3371: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3372: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3373: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3374: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3375: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3376: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3377: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3378: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3379: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3380: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3381: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3382: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3383: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3384: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3385: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3386: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3387: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3388: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3389: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3390: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3391: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3392: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3393: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3394: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3395: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3396: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3397: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3398: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3399: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3400: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3401: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3402: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3403: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3404: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3405: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3406: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3407: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3408: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3409: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3410: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3411: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3412: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3413: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3414: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3415: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3416: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3417: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3418: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3419: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3420: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3421: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3422: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3423: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3424: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3425: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3426: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3427: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3428: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3429: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3430: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3431: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3432: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3433: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3434: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3435: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3436: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3437: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3438: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3439: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3440: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3441: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3442: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3443: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3444: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3445: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3446: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3447: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3448: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3449: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3450: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3451: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3452: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3453: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3454: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3455: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3456: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3457: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3458: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3459: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3460: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3461: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3462: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3463: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3464: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3465: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3466: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3467: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3468: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3469: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3470: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3471: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3472: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3473: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3474: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3475: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3476: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3477: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3478: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3479: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3480: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3481: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3482: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3483: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3484: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3485: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3486: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3487: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3488: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3489: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3490: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3491: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3492: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3493: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3494: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3495: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3496: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3497: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3498: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3499: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3500: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3501: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3502: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3503: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3504: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3505: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3506: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3507: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3508: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3509: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3510: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3511: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3512: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3513: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3514: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3515: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3516: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3517: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3518: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3519: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3520: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3521: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3522: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3523: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3524: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3525: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3526: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3527: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3528: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3529: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3530: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3531: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3532: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3533: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3534: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3535: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3536: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3537: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3538: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3539: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3540: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3541: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3542: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3543: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3544: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3545: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3546: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3547: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3548: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3549: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3550: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3551: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3552: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3553: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3554: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3555: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3556: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3557: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3558: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3559: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3560: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3561: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3562: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3563: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3564: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3565: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3566: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3567: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3568: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3569: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3570: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3571: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3572: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3573: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3574: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3575: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3576: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3577: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3578: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3579: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3580: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3581: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3582: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3583: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3584: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3585: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3586: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3587: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3588: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3589: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3590: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3591: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3592: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
# BLOCO_EXPANSAO_REDE_3593: BR-01 US-01 GL-00 | MODOS=RE4,RE5,TERROR,GOW,XADREZ | PG_LOG10_ATIVO
