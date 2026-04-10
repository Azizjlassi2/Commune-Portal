# Plan d'Améliorations de Sécurité - Portail Communal

**Document**: Plan d'implémentation des 9 améliorations critiques  
**Date**: Avril 2026  
**Durée estimée**: 4 semaines  
**Impact**: Cloisonnement métier complet, isolation des données par département

---

## 📑 Table des matières

1. [Vue d'ensemble](#vue-densemble)
2. [Les 9 améliorations](#les-9-améliorations)
3. [Chronologie d'implémentation](#chronologie-dimmémentation)
4. [Détails des modifications](#détails-des-modifications)
5. [Validation et tests](#validation-et-tests)
6. [Architecture finale](#architecture-finale)

---

## 🎯 Vue d'ensemble

### Problème actuel

- Les agents peuvent voir les dossiers de tous les départements
- Pas de cloisonnement métier effectif
- Groupes spécialisés héritent de trop de droits
- Admin portail a accès aux modules ERP
- Pas de routage automatique des dossiers

### Objectif

Mettre en place une architecture de sécurité multicouche :

- **Isolation des données** par département via record rules
- **Groupes métier spécialisés** au lieu d'un groupe général
- **Séparation stricte** entre portail et ERP
- **Routage automatique** des dossiers au bon service

###

Un agent de Voirie ne voit que les plaintes de Voirie. Un gestionnaire budget n'a accès qu'aux budgets. Les maires peuvent gérer le portail sans toucher à la comptabilité.

---

## 📋 Les 9 Améliorations

### 1️⃣ Ajouter `assigned_department_id` aux modèles opérationnels

**Priorité**: 🔴 P0 (Critique)  
**Effort**: ⏱️ Moyen (2-3 jours)  
**Dépendance**: Aucune

#### Objectif

Chaque dossier citoyen (plainte, autorisation, réservation, etc.) doit être explicitement lié au département responsable.

#### Modifications

- **Fichier**: `models/portal_models.py`
- **Modèles affectés**:
  - `commune.complaint`
  - `commune.authorization`
  - `commune.reservation`
  - `commune.information_request`
  - `commune.association_request`

#### Code à ajouter

```python
assigned_department_id = fields.Many2one(
    'hr.department',
    string='Département Responsable',
    required=True,
    tracking=True,
    help="Département assigné pour le traitement de ce dossier"
)

assigned_date = fields.Datetime(
    string='Date d\'assignation',
    default=fields.Datetime.now,
    readonly=True
)

assigned_by_user_id = fields.Many2one(
    'res.users',
    string='Assigné par',
    readonly=True,
    default=lambda self: self.env.user
)

@api.onchange('category')
def _onchange_category_set_department(self):
    """Auto-assign department based on complaint category"""
    if self.category:
        category_mapping = {
            'voirie': 'voirie',
            'environnement': 'environnement',
            'eau': 'eau_et_assainissement',
            'electricite': 'technique',
            'urbanisme': 'urbanisme',
            'social': 'social',
            'autre': 'proximite',
        }
        dept_key = category_mapping.get(self.category, 'proximite')
        dept = self.env['hr.department'].search(
            [('name', 'ilike', dept_key)],
            limit=1
        )
        if dept:
            self.assigned_department_id = dept.id
```

#### Validation

- ✅ Champ `assigned_department_id` présent sur tous les modèles
- ✅ Valeur auto-remplie selon la catégorie choisie
- ✅ Changement de catégorie met à jour automatiquement le département
- ✅ Champ obligatoire à la création

---

### 2️⃣ Créer des règles d'enregistrement (Record Rules)

**Priorité**: 🔴 P0 (Critique)  
**Effort**: ⏱️ Moyen (3-4 jours)  
**Dépendance**: Amélioration #1

#### Objectif

Implémenter des `ir.rule` pour garantir l'isolation complète des données par département.

#### Fichier à créer

`security/record_rules.xml`

#### Règles à définir

**Pour les agents généraux** :

```xml
<!-- Agent ne voit/modifie que dossiers de son département -->
<record id="rule_complaint_agent_departement" model="ir.rule">
    <field name="name">Plaintes - Restriction par département</field>
    <field name="model_id" ref="model_commune_complaint" />
    <field name="groups" eval="[(4, ref('commune_portal.group_agent_general'))]" />
    <field name="domain_force">[('assigned_department_id', '=', user.agent_department.id)]</field>
    <field name="perm_read">1</field>
    <field name="perm_write">1</field>
    <field name="perm_create">0</field>
    <field name="perm_unlink">0</field>
</record>
```

**Pour les administrateurs** :

```xml
<!-- Admin voit tous les dossiers -->
<record id="rule_complaint_admin" model="ir.rule">
    <field name="name">Plaintes - Admin accès total</field>
    <field name="model_id" ref="model_commune_complaint" />
    <field name="groups" eval="[(4, ref('commune_portal.group_admin_commune'))]" />
    <field name="domain_force">[(1, '=', 1)]</field>
    <field name="perm_read">1</field>
    <field name="perm_write">1</field>
    <field name="perm_create">1</field>
    <field name="perm_unlink">1</field>
</record>
```

**À appliquer sur** :

- `commune.complaint`
- `commune.authorization`
- `commune.reservation`
- `commune.information_request`
- `commune.association_request`

#### Intégration

Ajouter à `__manifest__.py` AVANT `ir.model.access.csv` :

```python
'security/record_rules.xml',
```

#### Validation

- ✅ Un agent Voirie ne voit que plaintes assignées à Voirie
- ✅ Un agent Urbanisme ne voit que plaintes assignées à Urbanisme
- ✅ Un administrateur voit TOUS les dossiers
- ✅ Les citoyens peuvent créer des dossiers sans restriction
- ✅ Les agents ne peuvent que modifier (pas créer directement)

---

### 3️⃣ Document de sécurité interne

**Priorité**: 🟡 P2 (Moyenne - mais fait en parallèle)  
**Effort**: ⏱️ Faible (1 jour)  
**Dépendance**: Aucune

#### Objectif

Documenter la logique de sécurité pour les développeurs et administrateurs futurs.

#### Fichier à créer

`security/README.md`

#### Contenu

```markdown
# Sécurité du Portail Communal

## Hiérarchie des groupes

### User Base (Odoo)

- base.group_user

### Groups de Portail

- group_agent_operational (agents opérationnels)
  - group_agent_voirie
  - group_agent_urbanisme
  - group_agent_social
  - group_agent_technique
  - group_agent_environnement
  - group_agent_admin
  - group_agent_editeur
  - group_agent_gestion_eservices

- group_agent_gestion_budget (budget ISOLÉ)

- group_agent_conseil (lecture-only)

- group_admin_commune (admin portail)

- group_admin_portail (hérite ERP manager)

## Record Rules

Isolation par `assigned_department_id` :

- Agents: LIRE/ÉCRIRE uniquement leur département
- Admin: LIRE/ÉCRIRE/CRÉER/SUPPRIMER tout

## Bonnes pratiques

1. Ne pas ajouter group_agent_general à tout
2. Utiliser les groupes métier spécialisés
3. Tester les record rules après modifications
4. Tracer l'audit des réassignations
```

---

### 4️⃣ Corriger l'héritage des groupes spécialisés

**Priorité**: 🟠 P1 (Haute)  
**Effort**: ⏱️ Faible (1 jour)  
**Dépendance**: Aucune

#### Objectif

Les groupes spécialisés ne doivent hériter que des droits strictement nécessaires.

#### Modifications

**Fichier**: `security/security_groups.xml`

Avant :

```xml
<record id="group_agent_editeur" model="res.groups">
    <field name="name">Éditeur de Contenu</field>
    <field name="implied_ids" eval="[(4, ref('group_agent_general'))]" />
</record>
```

Après :

```xml
<record id="group_agent_editeur" model="res.groups">
    <field name="name">Éditeur de Contenu</field>
    <field name="privilege_id" ref="privilege_website" />
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]" />
    <!-- N'hérite PAS de group_agent_general -->
</record>

<record id="group_agent_gestion_budget" model="res.groups">
    <field name="name">Gestionnaire Budget &amp; Finances</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]" />
    <!-- N'hérite PAS de group_agent_general -->
</record>

<record id="group_agent_conseil" model="res.groups">
    <field name="name">Membre Conseil Municipal</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('base.group_portal'))]" />
    <!-- N'hérite PAS de group_agent_general -->
</record>
```

**Fichier**: `security/ir.model.access.csv`

```csv
# Éditeur
access_editeur_news,Éditeur - Actualités,model_commune_news,group_agent_editeur,1,1,1,1
access_editeur_event,Éditeur - Événements,model_commune_event,group_agent_editeur,1,1,1,1
access_editeur_complaint,Éditeur - Audit plaintes,model_commune_complaint,group_agent_editeur,1,0,0,0

# Budget
access_budget_budget,Budget - Budgets,model_commune_budget,group_agent_gestion_budget,1,1,1,1

# Conseil
access_conseil_council,Conseil - Réunions,model_commune_council_meeting,group_agent_conseil,1,1,1,1
access_conseil_complaint,Conseil - Audit plaintes,model_commune_complaint,group_agent_conseil,1,0,0,0
access_conseil_authorization,Conseil - Audit autorisations,model_commune_authorization,group_agent_conseil,1,0,0,0
```

#### Validation

- ✅ Éditeur peut créer/modifier actualités et événements SEULEMENT
- ✅ Gestionnaire budget peut accéder aux budgets SEULEMENT (pas opérationnels)
- ✅ Conseil a accès en lecture (audit) aux dossiers
- ✅ Pas d'accès administratif sans groupe admin explicite

---

### 5️⃣ Scinder `group_admin_portail`

**Priorité**: 🟠 P1 (Haute)  
**Effort**: ⏱️ Moyen (2 jours)  
**Dépendance**: Aucune

#### Objectif

Séparer les droits portail des droits ERP pour éviter les privilèges excessifs.

#### Modifications

**Fichier**: `security/security_groups.xml`

Ajouter un nouveau groupe :

```xml
<!-- NOUVEAU: Admin Commune (droits portail SEULEMENT) -->
<record id="group_admin_commune" model="res.groups">
    <field name="name">Administrateur Commune</field>
    <field name="privilege_id" ref="privilege_administration" />
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]" />
    <!-- NB: N'hérite PAS de base.group_erp_manager -->
</record>

<!-- ANCIEN: Conservé pour compatibilité -->
<record id="group_admin_portail" model="res.groups">
    <field name="name">Administrateur Portail</field>
    <field name="privilege_id" ref="privilege_administration" />
    <field name="implied_ids" eval="[(4, ref('base.group_erp_manager'))]" />
</record>
```

**Fichier**: `security/ir.model.access.csv`

Remplacer les modèles `commune.*` :

```csv
# Avant
access_admin_portail_complaint,Admin - Plaintes,model_commune_complaint,group_admin_portail,1,1,1,1

# Après
access_admin_commune_complaint,Admin Commune - Plaintes,model_commune_complaint,group_admin_commune,1,1,1,1
access_admin_commune_authorization,Admin Commune - Autorisations,model_commune_authorization,group_admin_commune,1,1,1,1
access_admin_commune_reservation,Admin Commune - Réservations,model_commune_reservation,group_admin_commune,1,1,1,1
access_admin_commune_budget,Admin Commune - Budgets,model_commune_budget,group_admin_commune,1,1,1,1
access_admin_commune_news,Admin Commune - Actualités,model_commune_news,group_admin_commune,1,1,1,1
access_admin_commune_event,Admin Commune - Événements,model_commune_event,group_admin_commune,1,1,1,1
access_admin_commune_council,Admin Commune - Conseil,model_commune_council_meeting,group_admin_commune,1,1,1,1
```

**Fichier**: `models/res_users.py`

```python
'maire': ['group_admin_commune'],
'adjoint_maire': ['group_admin_commune'],
'secretaire_general': ['group_admin_commune'],
'chef_cabinet': ['group_admin_commune'],
```

#### Validation

- ✅ Maires et adjoints peuvent gérer le portail
- ✅ Maires ne peuvent pas accéder aux modules Ventes, Comptabilité, HR, etc.
- ✅ Admins système (avec group_erp_manager) ont toujours leurs droits complets

---

### 6️⃣ Créer groupes métier spécialisés

**Priorité**: 🟠 P1 (Haute)  
**Effort**: ⏱️ Moyen-Élevé (3-4 jours)  
**Dépendance**: Amélioration #4

#### Objectif

Créer des groupes granulaires par famille métier pour un meilleur cloisonnement.

#### Nouveaux groupes

**Fichier**: `security/security_groups.xml`

```xml
<!-- GROUPE OPÉRATIONNEL DE BASE -->
<record id="group_agent_operational" model="res.groups">
    <field name="name">Agent Opérationnel</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('base.group_user'))]" />
</record>

<!-- GROUPES MÉTIER SPÉCIALISÉS -->
<record id="group_agent_voirie" model="res.groups">
    <field name="name">Agent Voirie &amp; Infrastructure</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>

<record id="group_agent_urbanisme" model="res.groups">
    <field name="name">Agent Urbanisme &amp; Construction</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>

<record id="group_agent_social" model="res.groups">
    <field name="name">Agent Affaires Sociales</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>

<record id="group_agent_technique" model="res.groups">
    <field name="name">Agent Technique &amp; Maintenance</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>

<record id="group_agent_environnement" model="res.groups">
    <field name="name">Agent Environnement &amp; Propreté</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>

<record id="group_agent_admin" model="res.groups">
    <field name="name">Agent Administration &amp; Support</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>

<!-- CONSERVATION BACKWARDS-COMPATIBILITÉ -->
<record id="group_agent_general" model="res.groups">
    <field name="name">Agent Municipal (Legacy)</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>

<!-- GROUPS SPÉCIALISÉS EXISTANTS -->
<record id="group_agent_gestion_eservices" model="res.groups">
    <field name="name">Gestionnaire E‑Services</field>
    <field name="privilege_id" ref="privilege_employees" />
    <field name="implied_ids" eval="[(4, ref('group_agent_operational'))]" />
</record>
```

#### Validation

- ✅ Groupes créés et hiérarchie correcte
- ✅ Héritage fonctionne comme prévu
- ✅ Compatibilité backwards avec group_agent_general

---

### 7️⃣ Mettre à jour `JOB_GROUP_MAPPING`

**Priorité**: 🟠 P1 (Haute)  
**Effort**: ⏱️ Moyen (2 jours)  
**Dépendance**: Améliorations #5, #6

#### Objectif

Assigner automatiquement les groupes spécialisés selon le rôle du user.

#### Modifications

**Fichier**: `models/res_users.py`

```python
JOB_GROUP_MAPPING = {
    # DIRECTION
    'maire': ['group_admin_commune'],
    'adjoint_maire': ['group_admin_commune'],
    'secretaire_general': ['group_admin_commune'],
    'chef_cabinet': ['group_admin_commune'],

    # ADMINISTRATION & SUPPORT
    'chef_service_administratif': ['group_agent_admin', 'group_admin_commune'],
    'agent_administratif': ['group_agent_admin'],
    'responsable_affaires_juridiques': ['group_agent_admin'],
    'responsable_ressources_humaines': ['group_agent_admin'],
    'chef_service_marches': ['group_agent_admin'],
    'responsable_approvisionnement': ['group_agent_admin'],

    # FINANCE & COMPTABILITÉ (ISOLÉ)
    'chef_service_financier': ['group_agent_gestion_budget'],
    'comptable': ['group_agent_gestion_budget'],
    'tresorier': ['group_agent_gestion_budget'],
    'responsable_budget': ['group_agent_gestion_budget'],

    # TECHNIQUE
    'chef_service_technique': ['group_agent_technique'],
    'ingenieur': ['group_agent_technique'],
    'technicien_superieur': ['group_agent_technique'],
    'technicien': ['group_agent_technique'],
    'agent_technique': ['group_agent_technique'],
    'chef_service_eau': ['group_agent_technique'],
    'technicien_eau': ['group_agent_technique'],
    'agent_eau': ['group_agent_technique'],

    # URBANISME & CONSTRUCTION
    'chef_service_urbanisme': ['group_agent_urbanisme'],
    'architecte': ['group_agent_urbanisme'],
    'urbaniste': ['group_agent_urbanisme'],
    'responsable_amenagement': ['group_agent_urbanisme'],

    # SOCIAL
    'chef_service_social': ['group_agent_social'],
    'assistant_social': ['group_agent_social'],

    # CULTURE & CONTENU
    'chef_service_culturel': ['group_agent_operational', 'group_agent_editeur'],
    'animateur_culturel': ['group_agent_operational', 'group_agent_editeur'],

    # ENVIRONNEMENT & PROPRETÉ
    'chef_service_environnement': ['group_agent_environnement'],
    'responsable_proprete': ['group_agent_environnement'],
    'agent_environnement': ['group_agent_environnement'],

    # VOIRIE & TRAVAUX
    'chef_service_voirie': ['group_agent_voirie'],
    'chef_service_travaux': ['group_agent_voirie'],
    'conducteur_travaux': ['group_agent_voirie'],
    'agent_voirie': ['group_agent_voirie'],

    # PROXIMITÉ & E-SERVICES
    'responsable_secteur': ['group_agent_operational', 'group_agent_gestion_eservices'],
    'chef_quartier': ['group_agent_operational', 'group_agent_gestion_eservices'],
    'delegue_municipal': ['group_agent_operational', 'group_agent_gestion_eservices'],

    # SÉCURITÉ & TRANSPORT
    'chef_securite': ['group_agent_operational'],
    'gardien': ['group_agent_operational'],
    'agent_securite': ['group_agent_operational'],
    'chef_service_transport': ['group_agent_operational'],
    'chauffeur': ['group_agent_operational'],

    # CONSEIL MUNICIPAL
    'membre_conseil': ['group_agent_conseil'],

    # AUTRE
    'autre': ['group_agent_operational'],
}
```

#### Validation

- ✅ Tous les rôles ont les groupes appropriés
- ✅ Budget est ISOLÉ (pas d'operational)
- ✅ Admin a les groupes admin appropriés
- ✅ Pas de surallocation de droits

---

### 8️⃣ Ajuster les droits du Conseil municipal

**Priorité**: 🟡 P2 (Moyenne)  
**Effort**: ⏱️ Faible (1 jour)  
**Dépendance**: Améliorations #4

#### Objectif

Les conseillers ont accès en lecture (audit) aux dossiers et accès complet au conseil.

#### Modifications

**Fichier**: `security/ir.model.access.csv`

```csv
# CONSEIL MUNICIPAL - Réunions
access_conseil_council_meeting,Conseil - Réunions,model_commune_council_meeting,group_agent_conseil,1,1,1,1

# CONSEIL MUNICIPAL - Audit (lecture seule)
access_conseil_complaint,Conseil - Audit plaintes,model_commune_complaint,group_agent_conseil,1,0,0,0
access_conseil_authorization,Conseil - Audit autorisations,model_commune_authorization,group_agent_conseil,1,0,0,0
access_conseil_reservation,Conseil - Audit réservations,model_commune_reservation,group_agent_conseil,1,0,0,0
access_conseil_budget,Conseil - Audit budget,model_commune_budget,group_agent_conseil,1,0,0,0
access_conseil_news,Conseil - Audit actualités,model_commune_news,group_agent_conseil,1,0,0,0
access_conseil_event,Conseil - Audit événements,model_commune_event,group_agent_conseil,1,0,0,0
```

#### Validation

- ✅ Conseillers voient TOUS les dossiers (pas de restriction département)
- ✅ Conseillers ne peuvent PAS modifier les opérationnels
- ✅ Conseillers ont accès complet au conseil municipal

---

### 9️⃣ Mettre en place un routage automatique

**Priorité**: 🟡 P2 (Moyenne)  
**Effort**: ⏱️ Élevé (4-5 jours)  
**Dépendance**: Amélioration #1

#### Objectif

Automatiser l'assignation des dossiers au département compétent basée sur la catégorie.

#### Fichier à créer

`models/workflow_assignment.py`

```python
# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class AssignmentMixin(models.AbstractModel):
    """Mixin pour l'assignation automatique des dossiers"""
    _name = 'commune.assignment.mixin'

    assigned_department_id = fields.Many2one(
        'hr.department',
        string='Département Assigné',
        required=True,
        tracking=True
    )

    assignment_date = fields.Datetime(
        string='Date d\'assignation',
        default=fields.Datetime.now,
        readonly=True
    )

    assigned_by_user_id = fields.Many2one(
        'res.users',
        string='Assigné par',
        readonly=True,
        default=lambda self: self.env.user
    )

    CATEGORY_DEPARTMENT_MAPPING = {
        'voirie': 'voirie',
        'environnement': 'environnement',
        'eau': 'eau_et_assainissement',
        'electricite': 'technique',
        'urbanisme': 'urbanisme',
        'social': 'social',
        'autre': 'proximite',
    }

    @api.model
    def _auto_assign_department(self, category):
        """Détermine le département compétent selon la catégorie"""
        dept_key = self.CATEGORY_DEPARTMENT_MAPPING.get(category, 'proximite')
        dept = self.env['hr.department'].search(
            [('name', 'ilike', dept_key)],
            limit=1
        )
        return dept

    @api.onchange('category')
    def _auto_assign_on_category_change(self):
        """Auto-assign department quand la catégorie change"""
        if hasattr(self, 'category') and self.category:
            dept = self._auto_assign_department(self.category)
            if dept:
                self.assigned_department_id = dept.id

    def action_reassign_department(self, new_department_id):
        """Réassigner le dossier à un autre département"""
        old_dept = self.assigned_department_id.name
        self.assigned_department_id = new_department_id
        self.assigned_by_user_id = self.env.user.id
        self.assignment_date = fields.Datetime.now()

        # Tracer l'action
        self.message_post(
            body=_(f"Dossier réassigné de {old_dept} à {new_department_id.name} par {self.env.user.name}"),
            message_type='comment',
            subtype_id=self.env.ref('mail.mt_comment').id
        )
```

#### Intégration aux modèles

```python
# Dans models/portal_models.py

class CommuneComplaint(models.Model):
    _name = 'commune.complaint'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'commune.assignment.mixin']
    # ... rest of code
```

#### Validation

- ✅ Dossiers auto-assignés au bon département
- ✅ Réassignation possible avec trace d'audit
- ✅ Historique conservé

---

## ⏱️ Chronologie d'implémentation

### Phase 1 - CRITIQUE (Semaine 1-2)

| Jour | Amélioration | Tâche                            | Durée |
| ---- | ------------ | -------------------------------- | ----- |
| 1-2  | #1           | Ajouter `assigned_department_id` | 2j    |
| 3-4  | #2           | Créer record_rules.xml           | 2j    |
| 5    | #3           | Documenter security/README.md    | 1j    |

**Livrables** : Dossiers isolés par département, record rules actives

---

### Phase 2 - HAUTE (Semaine 3)

| Jour | Amélioration | Tâche                       | Durée |
| ---- | ------------ | --------------------------- | ----- |
| 1    | #4           | Corriger héritage groupes   | 1j    |
| 2    | #5           | Scinder group_admin_portail | 1j    |
| 3-4  | #6           | Créer groupes métier        | 2j    |
| 5    | #7           | Maj JOB_GROUP_MAPPING       | 1j    |

**Livrables** : Groupes métier spécialisés, admin commune séparé

---

### Phase 3 - MOYENNE (Semaine 4)

| Jour | Amélioration | Tâche                       | Durée |
| ---- | ------------ | --------------------------- | ----- |
| 1    | #8           | Droits conseil municipal    | 1j    |
| 2-5  | #9           | Routage automatique         | 2j    |
| 5    | Tests        | Tests complets + validation | 1j    |

**Livrables** : Workflow automatique, tous les tests passent

---

## 🏗️ Architecture finale

### Hiérarchie des groupes

```
─── base.group_user (Odoo base)
    ├── group_agent_operational
    │   ├── group_agent_voirie → agents voirie
    │   ├── group_agent_urbanisme → agents urbanisme
    │   ├── group_agent_social → agents social
    │   ├── group_agent_technique → agents technique
    │   ├── group_agent_environnement → agents environnement
    │   ├── group_agent_admin → agents admin
    │   ├── group_agent_editeur → éditeurs contenu
    │   └── group_agent_gestion_eservices → e-services
    │
    ├── group_agent_gestion_budget (ISOLÉ) → financiers
    │
    ├── group_agent_conseil (base.portal) → conseillers
    │
    └── group_admin_commune → maires/adjoints

─── base.group_erp_manager
    └── group_admin_portail → admin ERP complet
```

### Flux de données

```
Citoyen
  ↓
Crée plainte (catégorie: Voirie)
  ↓
assigned_department_id = "Voirie" (auto)
  ↓
Record rule: Agent Voirie voit UNIQUEMENT plaintes Voirie
  ↓
Agent Voirie peut lire/modifier
Agent Urbanisme ne voit PAS
  ↓
Réassignation possible avec trace audit
```

### Contrôle d'accès

| Rôle                | Dossiers opérationnels    | Budgets       | Conseil       | Actualités    | Admin         |
| ------------------- | ------------------------- | ------------- | ------------- | ------------- | ------------- |
| Agent Voirie        | Lire/Modifier (Voirie)    | ✗             | ✗             | ✗             | ✗             |
| Agent Urbanisme     | Lire/Modifier (Urbanisme) | ✗             | ✗             | ✗             | ✗             |
| Gestionnaire Budget | ✗                         | Lire/Modifier | ✗             | ✗             | ✗             |
| Éditeur             | Lire (audit)              | ✗             | ✗             | Lire/Modifier | ✗             |
| Conseiller          | Lire (tous)               | Lire          | Lire/Modifier | ✗             | ✗             |
| Maire               | Lire/Modifier (tous)      | Lire/Modifier | Lire/Modifier | Lire/Modifier | Lire/Modifier |
| Admin Système       | Lire/Modifier (tous)      | Lire/Modifier | Lire/Modifier | Lire/Modifier | Lire/Modifier |

---

## ✅ Validation et tests

### Tests unitaires

- [ ] Fonction `_auto_assign_department()` retourne bon département
- [ ] Fonction `_onchange_category_set_department()` auto-remplit
- [ ] `JOB_GROUP_MAPPING` assigne bons groupes pour chaque rôle

### Tests d'intégration

- [ ] Agent Voirie voit UNIQUEMENT plaintes Voirie
- [ ] Agent Urbanisme voit UNIQUEMENT plaintes Urbanisme
- [ ] Gestionnaire budget ne voit pas plaintes
- [ ] Administrateur voit tous les dossiers
- [ ] Citoyen peut créer dossiers
- [ ] Record rules isolent bien par département

### Tests de sécurité

- [ ] Un agent ne peut pas élever ses droits
- [ ] Les groupes implicites fonctionnent correctement
- [ ] Pas d'accès croisé entre départements
- [ ] Admin commune n'a pas accès ERP
- [ ] Conseillers ne peuvent pas modifier opérationnels

### Scénarios critiques

**Scénario 1**: Agent Voirie crée compte

- ✅ Reçoit automatiquement `group_agent_voirie`
- ✅ Voit uniquement plaintes Voirie
- ✅ Ne voit pas plaintes Urbanisme

**Scénario 2**: Plainte reclassée

- ✅ Ancien département ne la voit plus
- ✅ Nouveau département la voit
- ✅ Trace d'audit créée

**Scénario 3**: Maire accède au portail

- ✅ Voit tous les dossiers
- ✅ Ne peut pas accéder à "Ventes" ou "Comptabilité"
- ✅ A accès complet à "Portail"

---

## 📊 Tableau d'implémentation

| #   | Amélioration      | Fichiers                                                     | Complexité | Dépendances |
| --- | ----------------- | ------------------------------------------------------------ | ---------- | ----------- |
| 1   | `department_id`   | `portal_models.py`                                           | 🟡 Moyen   | —           |
| 2   | Record rules      | `record_rules.xml`                                           | 🟡 Moyen   | #1          |
| 3   | Documentation     | `security/README.md`                                         | 🟢 Faible  | —           |
| 4   | Corriger héritage | `security_groups.xml`, `ir.model.access.csv`                 | 🟢 Faible  | —           |
| 5   | Split admin       | `security_groups.xml`, `ir.model.access.csv`, `res_users.py` | 🟡 Moyen   | —           |
| 6   | Groupes métier    | `security_groups.xml`                                        | 🟡 Moyen   | #4          |
| 7   | JOB_GROUP_MAPPING | `res_users.py`                                               | 🟡 Moyen   | #5, #6      |
| 8   | Conseil           | `ir.model.access.csv`                                        | 🟢 Faible  | #4          |
| 9   | Routage auto      | `workflow_assignment.py`                                     | 🔴 Élevé   | #1          |

---

## 📝 Notes importantes

### Backwards compatibility

- `group_agent_general` est conservé et hérite de `group_agent_operational`
- Les anciens mappings continuent de fonctionner
- Migration progressive possible

### Performance

- Record rules peuvent impacter performance sur gros volumes (index sur `assigned_department_id`)
- Tests de perf recommandés après Phase 1

### Migration

- Dossiers existants doivent être assignés manuellement ou via script
- Script de migration à créer si nécessaire

### Documentation

- Documentation utilisateur à créer pour expliquer les droits
- Formation équipe technique nécessaire

---

## 🎯 Résumé

Ce plan garantit :
✅ Isolement complet des données par département  
✅ Groupes métier spécialisés et granulaires  
✅ Séparation stricte portail/ERP  
✅ Routage automatique des dossiers  
✅ Audit et traçabilité complète  
✅ Évolutivité future

**Durée totale**: 4 semaines  
**Risque**: Faible (changements progressifs, tests à chaque phase)  
**Impact opérationnel**: Très positif (sécurité renforcée)
