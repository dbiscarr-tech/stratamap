# Plan 1.0.0: English by default, Spanish optional

Design approved on 2026-12-22. Vocabulary: `references/languages.md`.

- [x] 1. Package checker reads both languages (`verificar_paquete.py`), messages in English. Haiku; checked: `prueba_paquete.py` OK (128 cases), diff read
- [x] 2. Output checker and diagram lint read both languages, messages in English. Haiku; checked: `prueba_paquete.py` OK (131 cases), diff read
- [x] 3. Exporters write the words of the declared language, messages in English. Haiku; checked: `prueba_paquete.py` OK (134 cases), diff read
- [x] 4. Scripts renamed to English with Spanish shims; installer, adapters, delivery, doctor. Haiku; checked: `test_package.py` OK (146 cases), safety checks compared
- [x] 5. SKILL.md and references in English, without internal leftovers. Haiku; three inconsistencies fixed by the coordinator
- [x] 6. Templates and demo example in English (a Spanish package stays as a test fixture). Haiku; `test_package.py` OK
- [x] 7. README, SECURITY.md, CONTRIBUTING.md, CHANGELOG, CI templates, pinned images. Haiku; hook message test and lost aliases fixed by the coordinator, 153 cases OK
- [x] 8. Reviews, CI and pull request. Code (Sonnet) and security (Opus, two passes); `test_package.py` OK (169 cases)
