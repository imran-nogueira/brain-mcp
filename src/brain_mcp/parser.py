"""Parseur d'entités du cerveau (frontmatter YAML naïf + corps markdown).

Réutilise la même logique que `~/CLAUDE-SHARED/brain/_generer_vues.py` (split sur `---`,
YAML naïf ligne à ligne, strip des guillemets) pour rester cohérent avec le générateur
de vues existant. Étend cette logique pour conserver aussi le corps markdown, nécessaire
à `search_brain` (qui doit chercher dans le corps, pas seulement le frontmatter).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)
# Valeur entre guillemets suivie ou non d'un `# commentaire` (même règle que `lire_front`
# de `brain/modele.py`) : le `#` du dedans des guillemets fait partie de la valeur.
QUOTE_RE = re.compile(r'^"(.*)"\s*(?:#.*)?$')
# Preuves chiffrées (brain/preuves.py, source de la règle) : une ligne `  - {clé: valeur, …}` par preuve.
PREUVE_RE = re.compile(r"^\s+-\s*\{(.*)\}\s*$")
PAIRE_RE = re.compile(r'\s*([a-z_]+)\s*:\s*(?:"((?:[^"\\]|\\.)*)"|([^,]*?))\s*(?:,|$)')


def _parse_preuve(contenu: str) -> dict[str, str] | None:
    """Parse l'intérieur d'un `{...}` de preuve ; None si la ligne n'est pas lisible en entier."""
    d, pos = {}, 0
    while pos < len(contenu):
        m = PAIRE_RE.match(contenu, pos)
        if not m or m.end() == pos:
            return None
        quoted, nue = m.group(2), m.group(3)
        d[m.group(1)] = quoted.replace('\\"', '"') if quoted is not None else nue.strip()
        pos = m.end()
    return d


@dataclass
class Entity:
    """Une entité du cerveau : un fichier markdown = une entité."""

    slug: str
    path: Path
    fields: dict[str, str | list[str]] = field(default_factory=dict)
    corps: str = ""

    def get(self, key: str, default=None):
        return self.fields.get(key, default)

    def get_list(self, key: str) -> list[str]:
        v = self.fields.get(key, [])
        if isinstance(v, list):
            return v
        if isinstance(v, str) and v.strip():
            return [v.strip()]
        return []


def _sans_commentaire(v: str) -> str:
    """Retire un `# commentaire` YAML de fin de ligne, sauf entre guillemets (cf. `lire_front`)."""
    if QUOTE_RE.match(v):
        return v  # "valeur" # commentaire : traité par _parse_value, qui garde le # du dedans
    if v.startswith("#"):
        return ""  # clé vide suivie d'un commentaire
    return re.sub(r"\s+#.*$", "", v)


def _parse_value(raw: str) -> str | list[str]:
    """Parse une valeur de frontmatter : liste `[a, b]`, chaîne entre guillemets, ou brute."""
    v = _sans_commentaire(raw.strip())
    q = QUOTE_RE.match(v)
    if q:
        return q.group(1)
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        items = []
        for x in inner.split(","):
            x = x.strip()
            if len(x) >= 2 and x[0] == x[-1] == '"':
                x = x[1:-1]
            if x:
                items.append(x)
        return items
    return v


def parse_frontmatter(text: str) -> tuple[dict[str, str | list[str]], str]:
    """Découpe un fichier entité en (frontmatter, corps).

    Frontmatter : YAML naïf ligne par ligne (`clé: valeur`), pas de parseur YAML
    complet — cohérent avec `_generer_vues.py` puisque le cerveau reste à ~46 Ko / 58
    fichiers (pas besoin d'une dépendance YAML pour ça).
    """
    m = FRONTMATTER_RE.match(text.lstrip("\ufeff").replace("\r\n", "\n"))
    if not m:
        return {}, text.strip()

    raw_fm, corps = m.group(1), m.group(2)
    d: dict = {}
    cle = None
    for line in raw_fm.splitlines():
        if line.startswith((" ", "\t", "-")):
            # Élément d'une liste multi-ligne : jamais une clé (un `source:` de preuve
            # écraserait sinon la provenance de l'entité). Seule `preuves:` est lue.
            pm = PREUVE_RE.match(line)
            preuve = _parse_preuve(pm.group(1)) if pm else None
            if preuve is not None and cle == "preuves":
                if not isinstance(d.get("preuves"), list):
                    d["preuves"] = []
                d["preuves"].append(preuve)
            continue
        if ":" not in line or line.startswith("#"):
            continue
        k, v = line.split(":", 1)
        cle = k.strip()
        d[cle] = _parse_value(v)
    return d, corps.strip()


def parse_entity(path: Path) -> Entity:
    """Parse un fichier entité complet (frontmatter + corps)."""
    text = path.read_text(encoding="utf-8")
    fields_, corps = parse_frontmatter(text)
    slug = path.stem
    return Entity(slug=slug, path=path, fields=fields_, corps=corps)


def load_entities(directory: Path, sans_deprecated: bool = False) -> dict[str, Entity]:
    """Charge toutes les entités `.md` d'un dossier (projets/, competences/, contextes/).

    `sans_deprecated` écarte les entités marquées `deprecated: true` : c'est le cas des
    compétences retirées, que `brain/modele.py` ne charge pas non plus.
    """
    if not directory.is_dir():
        return {}
    out = {}
    for p in sorted(directory.glob("*.md")):
        if p.name.startswith(".") or not p.is_file():
            continue  # ._x.md (AppleDouble), verrous d'éditeur, dossier en .md
        e = parse_entity(p)
        if sans_deprecated and str(e.get("deprecated", "")).strip() == "true":
            continue
        out[e.slug] = e
    return out
