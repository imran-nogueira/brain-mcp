"""Fixtures pytest : un mini cerveau isolé (indépendant du vrai `~/CLAUDE-SHARED/brain/`
pour que les tests restent stables même si Imran édite ses entités)."""

from __future__ import annotations

from pathlib import Path

import pytest

from brain_mcp.brain import Brain

PROJET_A = """\
---
type: projet
nom: Projet Alpha
contexte: ctx-ecole
categorie: ia-data
role: solo
statut: livré
periode: 2026
stack: [python, nlp, skill-x]  # commentaire YAML de fin de ligne, ignoré
repo: ~/EPITECH/alpha
source: auto-déclaré
confidence: validé
portfolio_tier: vitrine
angle: "Un projet de démo, avec une virgule, dans l'angle. # pas un commentaire"
preuves:
  - {id: tests, fait: "Tests pytest", valeur: "12", source: "pytest -q", mesure_le: 2026-12-01, public: oui}
  - {id: interne, fait: "Chiffre interne", valeur: "3", source: "wc -l", mesure_le: 2026-12-01, public: non}
---

Corps du projet Alpha : un moteur NLP de démonstration.

<!-- 2026-07-18 — historique : ancien-terme-archive retiré de la fiche. -->

**Contexte :** [[ctx-ecole]]
"""

PROJET_B = """\
---
type: projet
nom: Projet Beta
contexte: ctx-perso
categorie: portfolio
role: solo
statut: en-cours
periode: 2026
stack: [nextjs, supabase, skill-x]
repo: ~/perso/beta
source: auto-déclaré
confidence: validé
portfolio_tier: fondation
angle: "Un side-project perso avec Supabase."
---

Corps du projet Beta : side-project perso.
"""

SKILL_X = """\
---
type: skill
nom: skill-x
categorie: data-ml
source: validé-imran
---

Skill X, portée par la stack d'Alpha et de Beta.
"""

SKILL_Y = """\
---
type: skill
nom: skill-y
categorie: devops
source: machine-scan
---

Skill Y, qu'aucune stack ne porte (environnement).
"""

CTX_ECOLE = """\
---
type: contexte
monde: epitech
nom: École — test
forme: ecole
organisation: Epitech Test
periode: 2025-2028
statut: en cours
source: validé-imran
confidence: validé
---

Contexte école de test.
"""

CTX_PERSO = """\
---
type: contexte
monde: perso
nom: Perso — test
forme: perso
organisation: —
periode: 2026
statut: en cours
source: validé-imran
confidence: validé
---

Contexte perso de test.
"""

SKILL_RETIREE = """\
---
type: skill
nom: skill-retiree
categorie: devops
source: machine-scan
deprecated: true
---

Compétence retirée : le serveur ne la charge pas.
"""

VUE_CONTEXTE = "# Contexte Claude — vue de test\n\nContenu factice.\n"


@pytest.fixture
def tmp_brain(tmp_path: Path) -> Brain:
    root = tmp_path / "brain"
    (root / "projets").mkdir(parents=True)
    (root / "competences").mkdir(parents=True)
    (root / "contextes").mkdir(parents=True)
    (root / "vues").mkdir(parents=True)
    (root.parent / "glossary").mkdir(parents=True)

    (root / "projets" / "proj-a.md").write_text(PROJET_A, encoding="utf-8")
    (root / "projets" / "proj-b.md").write_text(PROJET_B, encoding="utf-8")
    (root / "competences" / "skill-x.md").write_text(SKILL_X, encoding="utf-8")
    (root / "competences" / "skill-y.md").write_text(SKILL_Y, encoding="utf-8")
    (root / "competences" / "skill-retiree.md").write_text(SKILL_RETIREE, encoding="utf-8")
    (root / "contextes" / "ctx-ecole.md").write_text(CTX_ECOLE, encoding="utf-8")
    (root / "contextes" / "ctx-perso.md").write_text(CTX_PERSO, encoding="utf-8")
    (root / "vues" / "contexte-claude.md").write_text(VUE_CONTEXTE, encoding="utf-8")

    return Brain(brain_path=root)
