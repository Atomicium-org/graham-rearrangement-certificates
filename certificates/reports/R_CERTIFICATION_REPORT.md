# Rapport de backtest du bloc `R`

## Objet

Ce backtest cible le dernier verrou technique identifié dans le bloc `R` du manuscrit : vérifier que le support porteur

\[
\operatorname{Car}(\mathfrak T)
\]

est réellement calculable depuis un certificat fini, et que le shortcut d'une trace séparable se comporte comme annoncé.

## Modèle testé

Une transition certifiée est encodée par le tuple fini :

\[
\mathfrak T=(E^-,E^+,\mathfrak C,\mathfrak F,\mathfrak P,\mathfrak I,\mathfrak Q,\mathfrak S,\mathfrak D).
\]

L'outil calcule le support porteur comme union explicite des supports syntaxiques des champs : arêtes, cellules, frontières, chemins, intervalles, requêtes arithmétiques, certificats de simplicité et dépendances.

## Tests effectués

### 1. Démo séparable

Une orbite synthétique de cycles est construite : une arête est supprimée, puis restaurée plus tard ; la transition intermédiaire est portée par un support disjoint de l'ombre de la trace.

Résultat :

- orbite initiale fermée : oui ;
- condition `S1^flat` : oui ;
- shortcut exécutable : oui ;
- shortcut fermé : oui ;
- churn initial : `12` ;
- churn après shortcut : `6` ;
- churn strictement diminué : oui.

### 2. Démo de conflit lu mais non affecté

Une transition intermédiaire ne modifie pas l'ombre, mais lit un label de l'ombre via une requête arithmétique. Le test montre que le conflit est invisible pour le seul support affecté, mais détecté par `Car(T)`.

Résultat :

- `S1^flat` échoue ;
- l'intersection est détectée ;
- la table la classe comme requête arithmétique lisant un sous-objet dans l'ombre ;
- conclusion déclarée : bloc classé ou appel `C0` avec `Xi'<Xi`.

### 3. Couverture de la table d'intersection

Des conflits artificiels sont construits pour chaque origine syntaxique principale :

- arête / endpoint ;
- frontière ;
- chemin interne ;
- requête arithmétique ;
- certificat de simplicité ;
- dépendance de recollement.

Résultat : les six familles sont détectées et classées.

### 4. Essais randomisés

`1000` orbites synthétiques séparables sont générées et testées.

Résultat :

```text
Random trials: 1000/1000 passed
```

### 5. Énumération exhaustive de triples disjoints

Sur le modèle synthétique à `n=12` labels, l'outil énumère les paires admissibles de rotations 3-opt à supports disjoints.

Résultat :

```text
Exhaustive disjoint triples: 36 checked, 0 failed
```

## Résultat global du run

```text
R-certificate finite checker
============================
Unit tests: PASS (4 groups)
Random trials: 1000/1000 passed
Exhaustive disjoint triples: 36 checked, 0 failed
Overall: PASS
```

## Interprétation

Le backtest confirme que, dans le modèle fini implémenté :

1. `Car(T)` est calculé sans champ implicite ;
2. `S1^flat` détecte les conflits de lecture que le seul support affecté manquerait ;
3. les shortcuts séparables se contractent correctement ;
4. le churn diminue strictement dans les orbites testées ;
5. la table d'intersection est opérationnelle sur les origines syntaxiques principales.

## Limite

Ce résultat ne constitue pas une preuve formelle complète de la conjecture. Il donne un backtest sérieux du bloc `R` dans le langage fini de certificats. Dans ce dépôt, les autres briques locales disposent de leurs propres vérificateurs ; la limite restante est la couverture sémantique entre les cas mathématiques du manuscrit et les certificats finis acceptés par ces outils.
