## Quoi

<!-- Une ou deux phrases : ce que la PR change. -->

Closes #

## Pourquoi

<!-- Le besoin, et l'alternative écartée si c'est un choix structurant. -->

## Comment vérifier

<!-- Les commandes ou étapes pour le voir marcher. -->

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider
```

<!-- tests/test_parser.py se saute si ~/CLAUDE-SHARED/brain/projets/agentos-v2.md est absent (CI comprise) : c'est voulu. -->

## Checklist

- [ ] Un seul changement (sinon, découper)
- [ ] Tests ajoutés ou mis à jour, verts en local
- [ ] Lint et format passent en local
- [ ] Pas de secret ni de `.env` dans le diff
- [ ] Doc ou README à jour si le comportement change
