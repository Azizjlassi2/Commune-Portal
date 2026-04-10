# 🔐 Portail de la Commune - Documentation Technique

**Version**: 2.1 (Corrigée)
**Date**: Avril 2026
**Odoo Version**: 19 Community
**Phase**: Phase 1, 2 & 3 - ✅ **COMPLÉTÉES**
**Langues**: 🇹🇳 Arabe / 🇫🇷 Français (Bilingue natif)

---

## 📑 Table des matières

1. [Vue d'ensemble du projet](#vue-densemble-du-projet)
2. [Architecture de sécurité](#architecture-de-sécurité)
3. [Hiérarchie des groupes](#hiérarchie-des-groupes)
4. [Record Rules (Isolation & Accès)](#record-rules)
5. [Assignation des départements & Auto-Routage](#assignation-des-départements--auto-routage)
6. [Droits par rôle (Matrice complète)](#droits-par-rôle)
7. [ACL détaillée par modèle](#acl-détaillée-par-modèle)
8. [Fonctionnalités Clés](#fonctionnalités-clés)
9. [🛠️ Normes de Développement Odoo 19](#normes-de-développement-odoo-19)

---

## Vue d'ensemble du projet

Le **Portail de la Commune** est une solution Odoo 19 Community complète pour la gouvernance locale numérique et la modernisation des services communaux. Il transforme la relation administration-citoyen en offrant une plateforme bilingue, transparente, sécurisée et participative, conforme à la stratégie nationale d'e-gouvernance et aux exigences du PDUGL.

**Objectifs principaux** :

- Point d'accès unique pour les citoyens, associations, partenaires institutionnels et agents
- Digitalisation des E-Services (plaintes, autorisations de bâtir, accès à l'information, réservations)
- Transparence budgétaire et publication des données ouvertes (PIC, PAI, marchés publics, statistiques)
- Gouvernance participative (consultations publiques, conseils municipaux, programmes participatifs)
- Interopérabilité sécurisée via Web Services (JSON, XML, CSV, KML/SHP)

**Acteurs couverts** :

- 🧑‍💼 Citoyen & 👥 Association de la Société Civile
- 🏛️ Agent Municipal & Conseil Municipal
- 🔗 Partenaire Institutionnel (CPSCL, CFAD, FNVT, Ministères)
- ⚙️ Administrateur Système

---

## Architecture de sécurité

Le portail implémente une **sécurité multicouche** conforme Odoo 19 :

1. **Groupes de sécurité** (`res.groups` avec `privilege_id`) — 15 groupes
2. **Record Rules** (`ir.rule`) — 20 règles pour isolation par `assigned_department_id`
3. **ACL** (`ir.model.access.csv`) — 87 entrées pour permissions fines par groupe + modèle
4. **AssignmentMixin + AssignmentHistory** — routage automatique et audit trail complet

**Flux typique** :

```
Citoyen → Soumission formulaire
    → Onchange catégorie → Auto-assignation département (21 mappings)
    → Sauvegarde : assigned_department_id rempli
    → Record Rule : filtre visibilité par département
    → Agent du bon département traite le dossier
    → Réassignation possible → AssignmentHistory créé + message Chatter
```

---

## Hiérarchie des groupes

La hiérarchie complète telle qu'implémentée dans `security/security_groups.xml` :

```
base.group_portal
├── group_portail_citoyen          (privilege: Portal Users)
│   └── group_portail_association  (privilege: Portal Users)
├── group_portail_partenaire       (privilege: Portal Users)
└── group_agent_conseil            (privilege: Employees) ← AUDIT read-only

base.group_user
├── group_agent_operational        (privilege: Employees)
│   ├── group_agent_voirie         (privilege: Employees)
│   ├── group_agent_urbanisme      (privilege: Employees)
│   ├── group_agent_social         (privilege: Employees)
│   ├── group_agent_technique      (privilege: Employees)
│   ├── group_agent_environnement  (privilege: Employees)
│   ├── group_agent_admin          (privilege: Employees)
│   ├── group_agent_general        (privilege: Employees) ←Legacy / Backward compat
│   └── group_agent_gestion_eservices (privilege: Employees)
├── group_agent_gestion_budget     (privilege: Employees)  ← ISOLÉ (pas operational)
├── group_agent_editeur            (privilege: Website)    ← Contenu uniquement
└── group_admin_commune            (privilege: Administration) ← Direction, pas ERP

base.group_erp_manager
└── group_admin_portail            (privilege: Administration) ← ERP + Portail complet

base.group_system
└── group_admin_systeme            (privilege: Administration)

base.group_public
└── (utilisateurs non connectés — accès lecture données publiques)
```

> **Points clés :**
>
> - `group_portail_citoyen` hérite de `base.group_portal` (pas de `base.group_user`)
> - `group_portail_partenaire` est une branche séparée sous `base.group_portal`, il n'hérite **pas** de `group_portail_citoyen`
> - `group_agent_conseil` hérite de `base.group_portal` (lecture seule, pas d'accès interne)
> - `group_agent_gestion_budget` hérite directement de `base.group_user` — **complètement isolé** du flux opérationnel
> - `group_agent_editeur` hérite de `base.group_user` uniquement — pas d'accès aux dossiers opérationnels
> - `group_agent_general` est conservé pour **rétrocompatibilité** uniquement — nouveaux agents à assigner aux groupes spécialisés
> - `group_admin_portail` hérite de `base.group_erp_manager` — accès **ERP complet + tous modèles commune.\***

---

## Record Rules

Les 20 règles d'isolation implémentées dans `security/record_rules.xml` :

### Principe général

En Odoo, les Record Rules s'appliquent **en plus** des ACL. Les deux couches doivent autoriser l'accès pour qu'un enregistrement soit visible.

### Règles par type d'acteur

#### Agents opérationnels (`group_agent_operational`)

Appliquées sur : `commune.complaint`, `commune.authorization`, `commune.reservation`, `commune.information_request`, `commune.association_request`

```xml
domain_force = [('assigned_department_id', '=', user.agent_department.id)]
perm_read=1, perm_write=1, perm_create=0, perm_unlink=0
```

> L'agent voit et modifie **uniquement** les dossiers assignés à son département.
> `perm_create=0` signifie que la règle ne couvre pas la création — les citoyens créent leurs dossiers via leur propre règle.

#### Admin Commune (`group_admin_commune`)

Appliquées sur les mêmes 5 modèles opérationnels + `commune.budget`

```xml
domain_force = [(1, '=', 1)]
perm_read=1, perm_write=1, perm_create=1, perm_unlink=1
```

> Accès total sans filtre de département.

#### Conseil Municipal (`group_agent_conseil`)

Appliquées sur : `commune.complaint`, `commune.authorization` (audit read-only)

```xml
domain_force = [(1, '=', 1)]
perm_read=1, perm_write=0, perm_create=0, perm_unlink=0
```

> Voit tous les dossiers en **lecture seule** pour audit et transparence.

#### Citoyens (`group_portail_citoyen`)

Appliquées sur : `commune.complaint`, `commune.authorization`, `commune.reservation`, `commune.information_request`

```xml
domain_force = [('user_id', '=', user.id)]
perm_read=1, perm_write=1, perm_create=1, perm_unlink=0
```

> Le citoyen voit et gère **uniquement ses propres dossiers**.

#### Budget — Isolement complet

| Groupe                       | Domain  | Droits       |
| ---------------------------- | ------- | ------------ |
| `group_agent_gestion_budget` | `(1=1)` | R/W/C, pas D |
| `group_agent_conseil`        | `(1=1)` | R seul       |
| `group_admin_commune`        | `(1=1)` | R/W/C/D      |

> Les agents opérationnels n'ont **aucune record rule** sur `commune.budget` → accès impossible même si l'ACL l'autorisait.

---

## Assignation des départements & Auto-Routage

### Champs présents sur les 5 modèles opérationnels

Chaque dossier (`commune.complaint`, `commune.authorization`, `commune.reservation`, `commune.information_request`, `commune.association_request`) possède :

| Champ                    | Type                                  | Description              |
| ------------------------ | ------------------------------------- | ------------------------ |
| `assigned_department_id` | Many2one `hr.department` (indexé)     | Département responsable  |
| `assigned_date`          | Datetime (readonly, auto)             | Date/heure d'assignation |
| `assigned_by_user_id`    | Many2one `res.users` (readonly, auto) | Qui a assigné            |
| `assignment_history_ids` | One2many `commune.assignment.history` | Historique complet       |

### Auto-assignation (AssignmentMixin)

Déclenchée automatiquement par `@api.onchange` lors du choix de catégorie/type :

| Modèle              | Catégorie/Type                                                 | Département assigné |
| ------------------- | -------------------------------------------------------------- | ------------------- |
| Plainte             | `voirie`                                                       | Voirie              |
| Plainte             | `environnement`                                                | Environnement       |
| Plainte             | `eau`                                                          | Technique           |
| Plainte             | `electricite`                                                  | Technique           |
| Plainte             | `urbanisme`                                                    | Urbanisme           |
| Plainte             | `social`                                                       | Social              |
| Plainte             | `autre`                                                        | Administration      |
| Autorisation        | Tous types                                                     | Urbanisme           |
| Réservation         | Tous types                                                     | Administration      |
| Demande d'info      | `budget`, `marche_public`, `conseil_municipal`, `statistiques` | Administration      |
| Demande association | `subvention`, `autorisation`, `salle`                          | Administration      |

### Réassignation manuelle avec audit

```python
record.action_reassign_department(
    new_department_id=dept.id,
    reason="Motif de la réassignation"
)
# → Crée AssignmentHistory (old_dept, new_dept, reason, user, date)
# → Met à jour assigned_department_id
# → Ajoute message Chatter automatique
```

---

## Droits par rôle

### Matrice complète

| Groupe                          | Plaintes / Autorisations   | Réservations / Info | Budget  | Conseil Municipal | News / Events | Données publiques | Accès ERP |
| ------------------------------- | -------------------------- | ------------------- | ------- | ----------------- | ------------- | ----------------- | --------- |
| `base.group_public`             | ✗                          | ✗                   | R seul  | ✗                 | R seul        | R seul            | ✗         |
| `group_portail_citoyen`         | R/W/C propres dossiers     | R/W/C propres       | R seul  | ✗                 | R seul        | R seul            | ✗         |
| `group_portail_association`     | R/W/C propres dossiers     | R/W/C propres       | R seul  | ✗                 | R seul        | R seul            | ✗         |
| `group_portail_partenaire`      | ✗                          | ✗                   | ✗       | ✗                 | ✗             | R seul            | ✗         |
| `group_agent_voirie`            | R/W dept Voirie            | R/W dept            | ✗       | ✗                 | ✗             | R/W/C/D           | ✗         |
| `group_agent_urbanisme`         | R/W dept Urbanisme         | R/W dept            | ✗       | ✗                 | ✗             | R/W/C/D           | ✗         |
| `group_agent_social`            | R/W dept Social            | R/W dept            | ✗       | ✗                 | ✗             | R/W/C/D           | ✗         |
| `group_agent_technique`         | R/W dept Technique         | R/W dept            | ✗       | ✗                 | ✗             | R/W/C/D           | ✗         |
| `group_agent_environnement`     | R/W dept Environnement     | R/W dept            | ✗       | ✗                 | ✗             | R/W/C/D           | ✗         |
| `group_agent_admin`             | R/W dept Admin             | R/W dept            | ✗       | ✗                 | ✗             | R/W/C/D           | ✗         |
| `group_agent_gestion_eservices` | R/W dept (via operational) | R/W dept            | ✗       | ✗                 | ✗             | R/W/C/D           | ✗         |
| `group_agent_gestion_budget`    | ✗                          | ✗                   | R/W/C   | ✗                 | ✗             | ✗                 | ✗         |
| `group_agent_editeur`           | ✗                          | ✗                   | ✗       | ✗                 | R/W/C/D       | ✗                 | ✗         |
| `group_agent_conseil`           | R seul (audit)             | R seul (audit)      | R seul  | R/W/C/D           | R seul        | ✗                 | ✗         |
| `group_admin_commune`           | R/W/C/D tous               | R/W/C/D tous        | R/W/C/D | R/W/C/D           | R/W/C/D       | R/W/C/D           | ✗         |
| `group_admin_portail`           | R/W/C/D tous ⚠️            | R/W/C/D tous        | R/W/C/D | R/W/C/D           | R/W/C/D       | R/W/C/D           | ✅        |
| `group_admin_systeme`           | R/W/C/D tous               | R/W/C/D tous        | R/W/C/D | R/W/C/D           | R/W/C/D       | R/W/C/D           | ✅        |

**Légende** : R=Lecture, W=Écriture, C=Création, D=Suppression

> ⚠️ **Note `group_admin_portail`** : Ce groupe hérite de `base.group_erp_manager` ET dispose d'ACL complètes sur tous les modèles `commune.*`. Il a donc un double accès ERP + Portail. Si l'intention est de restreindre cet accès au seul ERP, les entrées ACL `access_admin_portail_*` doivent être retirées.

### Légende des restrictions par département

Les groupes agents (`group_agent_voirie`, `group_agent_urbanisme`, etc.) accèdent aux dossiers opérationnels via deux conditions cumulatives :

1. **ACL** : `group_agent_general` (ancêtre commun via héritage) donne perm_read/write/create/unlink=1
2. **Record Rule** : `group_agent_operational` filtre par `assigned_department_id = user.agent_department.id`

Le filtrage effectif est donc géré par la Record Rule, pas par l'ACL. Cela implique que `user.agent_department` **doit être renseigné** sur chaque agent pour que l'isolation fonctionne.

---

## ACL détaillée par modèle

Résumé des entrées `ir.model.access.csv` (87 entrées totales) :

### `commune.complaint` (et modèles opérationnels similaires)

| Groupe                  | R   | W   | C   | D   | Via                                                   |
| ----------------------- | --- | --- | --- | --- | ----------------------------------------------------- |
| `group_portail_citoyen` | ✅  | ✅  | ✅  | ✗   | ACL direct                                            |
| `group_agent_general`   | ✅  | ✅  | ✅  | ✅  | ACL direct (hérité par tous les agents opérationnels) |
| `group_agent_conseil`   | ✅  | ✗   | ✗   | ✗   | ACL audit                                             |
| `group_admin_commune`   | ✅  | ✅  | ✅  | ✅  | ACL direct                                            |
| `group_admin_portail`   | ✅  | ✅  | ✅  | ✅  | ACL direct                                            |
| `group_admin_systeme`   | ✅  | ✅  | ✅  | ✅  | ACL direct                                            |

### `commune.budget`

| Groupe                       | R   | W   | C   | D   |
| ---------------------------- | --- | --- | --- | --- |
| `base.group_public`          | ✅  | ✗   | ✗   | ✗   |
| `group_portail_citoyen`      | ✅  | ✗   | ✗   | ✗   |
| `group_agent_gestion_budget` | ✅  | ✅  | ✅  | ✅  |
| `group_agent_conseil`        | ✅  | ✗   | ✗   | ✗   |
| `group_admin_commune`        | ✅  | ✅  | ✅  | ✅  |
| `group_admin_portail`        | ✅  | ✅  | ✅  | ✅  |
| `group_admin_systeme`        | ✅  | ✅  | ✅  | ✅  |

> Les agents opérationnels n'ont **aucune entrée ACL** sur `commune.budget` → accès interdit à la source.

### `commune.news` / `commune.event`

| Groupe                  | R   | W   | C   | D   |
| ----------------------- | --- | --- | --- | --- |
| `base.group_public`     | ✅  | ✗   | ✗   | ✗   |
| `group_portail_citoyen` | ✅  | ✗   | ✗   | ✗   |
| `group_agent_editeur`   | ✅  | ✅  | ✅  | ✅  |
| `group_agent_conseil`   | ✅  | ✗   | ✗   | ✗   |
| `group_admin_commune`   | ✅  | ✅  | ✅  | ✅  |
| `group_admin_portail`   | ✅  | ✅  | ✅  | ✅  |
| `group_admin_systeme`   | ✅  | ✅  | ✅  | ✅  |

### `commune.council_meeting`

| Groupe                | R   | W   | C   | D   |
| --------------------- | --- | --- | --- | --- |
| `group_agent_conseil` | ✅  | ✅  | ✅  | ✅  |
| `group_admin_commune` | ✅  | ✅  | ✅  | ✅  |
| `group_admin_portail` | ✅  | ✅  | ✅  | ✅  |
| `group_admin_systeme` | ✅  | ✅  | ✅  | ✅  |

---

## Fonctionnalités Clés

### 🌐 FrontOffice (Portail Public)

- Page d'accueil dynamique : actualités, grille E-Services, calendrier public, bandeau défilant
- Navigation bilingue (AR/FR) sans redirection forcée, moteur de recherche, plan du site, mentions légales
- Visualisation interactive : budgets, PIC/PAI, statistiques, cartographie (Google/OSM/Bing)
- E-Services : plaintes, autorisations de bâtir, accès à l'information, réservations (salle des fêtes, souk)
- Gouvernance : consultations publiques, résultats (PAI, PIC, PGES), suivi conseil municipal
- Communication : newsletter trimestrielle, FAQ, annuaires (société civile, établissements, urgences)

### 🔙 BackOffice (Administration)

- CMS sécurisé : gestion actualités, événements, galerie photos, liens utiles, FAQ
- Workflow E-Services : traitement, réponses (fichiers/texte), suivi, statistiques par catégorie
- Gestion budgétaire : prévisions/réalisations, visualisations graphiques, exports multi-formats
- Gestion des réservations & calendriers (commissions, conseils, notifications email)
- Espace E-Fonctionnaire : guides, formations, assistance technique

### 🔌 Web Services & Interopérabilité

- Endpoints sécurisés (JSON-RPC/REST) pour échanges avec tutelles & partenaires
- Formats ouverts : JSON, XML, CSV, KML, SHP (cartographie)
- Journalisation d'audit & contrôle d'accès par rôles

### 🔄 Machines d'état (Workflow)

#### Plainte / Réclamation

```
[Brouillon] → [Soumis] → [Reçu] → [En Traitement] → [Résolu]
                  ↓         ↓             ↓
              [Annulé]  [Rejeté]      [Rejeté]
```

| Transition             | Condition requise                      |
| ---------------------- | -------------------------------------- |
| Soumis → Reçu          | Aucune                                 |
| Reçu → En Traitement   | `assigned_to` obligatoire              |
| En Traitement → Résolu | `response` obligatoire                 |
| \* → Rejeté            | `response` (justification) obligatoire |

#### Autorisation de Bâtir

```
[Brouillon] → [Soumis] → [Reçu] → [En Commission] → [Approuvé]
                  ↓         ↓              ↓
              [Annulé]  [Rejeté]       [Rejeté]
```

| Transition               | Condition requise                   |
| ------------------------ | ----------------------------------- |
| Reçu → En Commission     | `commission_date` (auto si absente) |
| En Commission → Approuvé | `response` obligatoire              |
| \* → Rejeté              | `response` (motif) obligatoire      |

---

## 🛠️ Normes de Développement Odoo 19

Ce projet **respecte strictement les conventions Odoo 19**. Tout contributeur doit appliquer :

| Catégorie             | Règle Odoo 19                                                                                                                                                                         |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Imports**           | `from odoo.modules.registry import Registry` (pas `odoo.registry`)<br>`import xlsxwriter` (pas `odoo.tools.misc`)<br>`from odoo.fields import Domain` (pas `odoo.osv.expression`)     |
| **Environnement**     | `self.env.uid` & `self.env.context` (jamais `_uid`/`_context`)                                                                                                                        |
| **ORM Search**        | `self._search(domain, bypass_access=True)`<br>⚠️ `_where_calc()` & `_apply_ir_rules()` sont **supprimés**                                                                             |
| **HTTP Routes**       | Toujours `type='jsonrpc'` dans `@http.route` (pas `type='json'`)                                                                                                                      |
| **Champs renommés**   | `tax_ids`, `product_uom_id`, `user_ids`, `group_ids`, `relative_factor`, `relative_uom_id`<br>Appliquer partout : Python, XML, QWeb, domaines                                         |
| **Sécurité/Groupes**  | `res.groups` utilise `privilege_id` (pas `category_id`)<br>Relations utilisateurs : `user_ids` (pas `users`)<br>Ne jamais combiner `sudo=True` + `group_ids` dans `ir.actions.server` |
| **Menus**             | Utiliser `action_id` & `action_model`. Accès via `group_ids`                                                                                                                          |
| **Vues XML**          | Kanban : `<card>` (pas `<kanban-box>`)<br>Recherche : `<group>` sans attributs `expand`/`string`                                                                                      |
| **Modèles supprimés** | `res.partner.title`, `mobile` (utiliser `phone`), `uom.category`, `uom_type`, `_sql_constraints` sur `res.groups`                                                                     |

> 📖 _Référence complète : `odoo instructions.txt`_

---

## 📋 Checklist pré-production

Avant tout déploiement, vérifier :

- [ ] Tous les agents ont `user.agent_department` renseigné (sinon Record Rules dysfonctionnelles)
- [ ] Tous les dossiers existants ont `assigned_department_id` renseigné (sinon invisibles)
- [ ] Les départements `hr.department` existent en base (Voirie, Urbanisme, Technique, Social, Environnement, Administration)
- [ ] `group_admin_portail` : confirmer si l'accès aux modèles `commune.*` est intentionnel ou à restreindre
- [ ] Tester : agent Voirie ne voit pas les plaintes Urbanisme
- [ ] Tester : gestionnaire budget ne voit pas les plaintes opérationnelles
- [ ] Tester : conseil municipal voit tout en lecture seule uniquement
- [ ] Tester : citoyen ne voit que ses propres dossiers

---

## 📁 Fichiers de sécurité

| Fichier                            | Contenu                             |
| ---------------------------------- | ----------------------------------- |
| `security/security_categories.xml` | 1 catégorie `ir.module.category`    |
| `security/security_privileges.xml` | 5 privileges `res.groups.privilege` |
| `security/security_groups.xml`     | 15 groupes `res.groups`             |
| `security/record_rules.xml`        | 20 règles `ir.rule`                 |
| `security/ir.model.access.csv`     | 87 entrées ACL                      |

**Ordre de chargement obligatoire dans `__manifest__.py`** :

```python
'data': [
    'security/security_categories.xml',
    'security/security_privileges.xml',
    'security/security_groups.xml',
    'security/record_rules.xml',
    'security/ir.model.access.csv',
    # ... vues et données ensuite
],
```

---

**Dernière mise à jour** : Avril 2026 — v2.1 (Hiérarchie groupes, matrice droits et ACL corrigées et complétées)
