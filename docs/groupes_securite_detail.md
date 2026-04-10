# Groupes de sécurité détaillés

Ce document décrit en détail chaque groupe de sécurité défini dans le module `commune_portal`, y compris leurs droits d'accès, limitations et utilisation dans les rôles.

## 1. `group_portail_citoyen`

### Description

- **Nom** : Citoyen
- **Type** : Utilisateur externe du portail
- **Implications** : Aucune (groupe de base pour citoyens)

### Droits d'accès

Ce groupe accorde un accès en lecture seule à plusieurs modèles :

- `commune.complaint` : Lecture uniquement (citoyens peuvent soumettre et suivre leurs propres plaintes)
- `commune.authorization` : Lecture uniquement (citoyens peuvent soumettre et suivre leurs demandes d'autorisation)
- `commune.reservation` : Lecture uniquement (citoyens peuvent soumettre et suivre leurs réservations)
- `commune.information_request` : Lecture uniquement (citoyens peuvent soumettre et suivre leurs demandes d'information)
- `commune.consultation` : Lecture uniquement (citoyens peuvent consulter les consultations publiques)
- `commune.consultation_participation` : Lecture/écriture/création (citoyens peuvent participer aux consultations)
- `commune.news` : Lecture uniquement (accès aux actualités)
- `commune.event` : Lecture uniquement (accès aux événements)
- `commune.budget` : Lecture uniquement (accès en lecture aux budgets communaux)
- `commune.association` : Lecture uniquement
- `commune.contact` : Lecture uniquement
- `commune.organization` : Lecture uniquement

### Ce qu'il n'inclut pas

- Aucun accès en écriture ou suppression aux modèles ci-dessus (sauf participation aux consultations)
- Aucun accès aux fonctionnalités internes ou administratives
- Aucun accès aux données sensibles ou budgétaires en écriture

### Utilisation dans les rôles

- Utilisé automatiquement pour tous les utilisateurs de type "Citoyen"
- Base pour les groupes d'associations et partenaires

## 2. `group_portail_association`

### Description

- **Nom** : Association Civile
- **Type** : Utilisateur externe du portail
- **Implications** : Hérite de `group_portail_citoyen`

### Droits d'accès

Hérite de tous les droits de `group_portail_citoyen` plus :

- `commune.association` : Lecture/écriture/création (gestion de leur propre profil d'association)
- `commune.association_request` : Lecture/écriture/création (soumission de demandes d'association)

### Ce qu'il n'inclut pas

- Aucun accès aux fonctionnalités internes municipales
- Aucun accès aux budgets ou finances
- Aucun accès à la gestion des événements ou actualités

### Utilisation dans les rôles

- Utilisé automatiquement pour les utilisateurs de type "Association"
- Rôles : Associations civiles souhaitant s'inscrire ou gérer leur profil

## 3. `group_portail_partenaire`

### Description

- **Nom** : Partenaire Institutionnel
- **Type** : Utilisateur externe du portail
- **Implications** : Hérite de `base.group_portal`

### Droits d'accès

- `commune.public_data` : Lecture uniquement (accès aux données publiques partagées avec les partenaires)

### Ce qu'il n'inclut pas

- Aucun accès aux plaintes, autorisations ou autres demandes citoyennes
- Aucun accès en écriture
- Aucun accès aux fonctionnalités internes

### Utilisation dans les rôles

- Utilisé automatiquement pour les utilisateurs de type "Partenaire Institutionnel"
- Rôles : Institutions partenaires travaillant avec la commune

## 4. `group_agent_general`

### Description

- **Nom** : Agent Municipal
- **Type** : Employé interne
- **Implications** : Hérite de `base.group_user`

### Droits d'accès

Accès complet (lecture/écriture/création/suppression) aux modèles opérationnels :

- `commune.complaint` : Gestion complète des plaintes citoyennes
- `commune.authorization` : Gestion complète des demandes d'autorisation
- `commune.reservation` : Gestion complète des réservations
- `commune.information_request` : Gestion complète des demandes d'information
- `commune.consultation` : Gestion complète des consultations publiques
- `commune.consultation_participation` : Gestion complète des participations
- `commune.association` : Gestion complète des associations
- `commune.association_request` : Gestion complète des demandes d'association
- `commune.contact` : Gestion complète des contacts
- `commune.organization` : Gestion complète des organisations
- `commune.public_data` : Gestion complète des données publiques

### Ce qu'il n'inclut pas

- Aucun accès aux budgets (`commune.budget`)
- Aucun accès aux actualités et événements (`commune.news`, `commune.event`)
- Aucun accès aux réunions du conseil (`commune.council_meeting`)
- Aucun accès administratif ou système

### Utilisation dans les rôles

- Rôles de base pour la plupart des agents municipaux :
  - Agent Administratif
  - Responsable Affaires Juridiques
  - Responsable Ressources Humaines
  - Chef de Service Technique
  - Ingénieur
  - Technicien Supérieur
  - Technicien
  - Agent Technique
  - Chef de Service Urbanisme
  - Architecte
  - Urbaniste
  - Responsable Aménagement du Territoire
  - Chef de Service Social
  - Assistant Social
  - Chef de Service Environnement
  - Responsable Propreté
  - Agent Environnement
  - Chef de Service Voirie
  - Chef de Service Travaux
  - Conducteur de Travaux
  - Agent Voirie
  - Chef de Service Eau et Assainissement
  - Technicien Eau
  - Agent Eau
  - Chef de Service Marchés Publics
  - Responsable Approvisionnement
  - Chef de Sécurité
  - Gardien
  - Agent de Sécurité
  - Chef de Service Transport
  - Chauffeur
  - Autre

## 5. `group_agent_gestion_eservices`

### Description

- **Nom** : Gestionnaire E-Services
- **Type** : Employé interne spécialisé
- **Implications** : Hérite de `group_agent_general`

### Droits d'accès

Hérite de tous les droits de `group_agent_general`. Aucun droit supplémentaire spécifique défini dans les règles d'accès actuelles (conçu pour la gestion des services numériques et du portail).

### Ce qu'il n'inclut pas

- Aucun accès spécifique aux modèles budgétaires, éditoriaux ou du conseil
- Fonctions e-services peuvent nécessiter des droits supplémentaires selon l'implémentation

### Utilisation dans les rôles

- Rôles de proximité et services numériques :
  - Responsable de Secteur
  - Chef de Quartier
  - Délégué Municipal

## 6. `group_agent_gestion_budget`

### Description

- **Nom** : Gestionnaire Budget & Finances
- **Type** : Employé interne spécialisé
- **Implications** : Hérite de `group_agent_general`

### Droits d'accès

Hérite de tous les droits de `group_agent_general` plus :

- `commune.budget` : Accès complet (lecture/écriture/création/suppression) aux budgets communaux

### Ce qu'il n'inclut pas

- Aucun accès aux actualités, événements ou réunions du conseil
- Aucun accès administratif

### Utilisation dans les rôles

- Rôles financiers et budgétaires :
  - Chef de Service Financier
  - Comptable
  - Trésorier
  - Responsable Budget

## 7. `group_agent_conseil`

### Description

- **Nom** : Membre Conseil Municipal
- **Type** : Employé interne spécialisé
- **Implications** : Hérite de `group_agent_general`

### Droits d'accès

Hérite de tous les droits de `group_agent_general` plus :

- `commune.council_meeting` : Accès complet aux réunions du conseil municipal

### Ce qu'il n'inclut pas

- Aucun accès aux budgets, actualités ou événements
- Aucun accès administratif

### Utilisation dans les rôles

- Rôles du conseil municipal :
  - Membre du Conseil Municipal

## 8. `group_agent_editeur`

### Description

- **Nom** : Éditeur de Contenu
- **Type** : Employé interne spécialisé
- **Implications** : Hérite de `group_agent_general`

### Droits d'accès

Hérite de tous les droits de `group_agent_general` plus :

- `commune.news` : Accès complet aux actualités
- `commune.event` : Accès complet aux événements

### Ce qu'il n'inclut pas

- Aucun accès aux budgets ou réunions du conseil
- Aucun accès administratif

### Utilisation dans les rôles

- Rôles culturels et de communication :
  - Chef de Service Culturel
  - Animateur Culturel

## 9. `group_admin_portail`

### Description

- **Nom** : Administrateur Portail
- **Type** : Administrateur
- **Implications** : Hérite de `base.group_erp_manager`

### Droits d'accès

Accès complet à tous les modèles du module :

- Tous les modèles `commune.*` : Lecture/écriture/création/suppression complète

### Ce qu'il n'inclut pas

- Aucun accès aux réglages système Odoo de base (nécessite `group_admin_systeme`)

### Utilisation dans les rôles

- Rôles de direction et administration :
  - Maire
  - Adjoint au Maire
  - Secrétaire Général
  - Chef de Cabinet
  - Chef de Service Administratif

## 10. `group_admin_systeme`

### Description

- **Nom** : Administrateur Système
- **Type** : Administrateur système
- **Implications** : Hérite de `base.group_system`

### Droits d'accès

Accès complet à tous les modèles du module :

- Tous les modèles `commune.*` : Lecture/écriture/création/suppression complète
- Accès aux réglages système Odoo

### Ce qu'il n'inclut pas

- Aucun accès restreint (droits complets sur le système)

### Utilisation dans les rôles

- Rôles techniques avancés (non spécifiquement assignés dans les mappings actuels, mais disponibles pour les administrateurs système)

## Notes générales

- **Héritage des groupes** : Les groupes spécialisés héritent des droits des groupes généraux via le mécanisme `implied_ids` d'Odoo.
- **Assignation automatique** : Les groupes sont assignés automatiquement selon le type d'utilisateur et le rôle via les mappings dans `res_users.py`.
- **Validation** : La compatibilité rôle/département est vérifiée avant l'assignation des groupes.
- **Évolution** : Ce document reflète la configuration actuelle ; des modifications peuvent être apportées selon les besoins fonctionnels.
