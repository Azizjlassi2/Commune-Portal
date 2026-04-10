# Départements, rôles et groupes de sécurité

Ce document décrit les départements municipaux, les rôles associés et les groupes de sécurité définis dans le module `commune_portal`, ainsi que leurs responsabilités et capacités.

## 1. Départements

### Direction

- Poste principaux:
  - Maire
  - Adjoint au Maire
  - Chef de Cabinet
  - Membre du Conseil Municipal
- Description:
  - Pilote la stratégie globale de la commune.
  - Prend les décisions politiques et supervise les services opérationnels.

### Administration

- Poste principaux:
  - Secrétaire Général
  - Chef de Service Administratif
  - Agent Administratif
  - Responsable Affaires Juridiques
  - Responsable Ressources Humaines
- Description:
  - Gère les fonctions support et les services internes.
  - Assure le suivi administratif, juridique et des ressources humaines.

### Juridique

- Poste principaux:
  - Responsable Affaires Juridiques
- Description:
  - Traite les questions juridiques de la collectivité.
  - Conseille sur la conformité, les contrats et les litiges.

### Ressources Humaines

- Poste principaux:
  - Responsable Ressources Humaines
- Description:
  - Gère les recrutements, carrières, paies et relations sociales.

### Finance

- Poste principaux:
  - Chef de Service Financier
  - Trésorier
- Description:
  - Supervise la gestion financière et la trésorerie.
  - Prépare les budgets et contrôle les flux financiers.

### Comptabilité

- Poste principaux:
  - Comptable
- Description:
  - Enregistre et contrôle les opérations comptables.
  - Prépare les états financiers.

### Budget

- Poste principaux:
  - Responsable Budget
- Description:
  - Pilote la préparation et le suivi des budgets.
  - Assure l’équilibre budgétaire.

### Technique

- Poste principaux:
  - Chef de Service Technique
  - Ingénieur
  - Technicien Supérieur
  - Technicien
  - Agent Technique
- Description:
  - Gère les infrastructures, équipements et opérations techniques.
  - Supervise les études et les chantiers.

### Urbanisme

- Poste principaux:
  - Chef de Service Urbanisme
  - Architecte
  - Urbaniste
  - Responsable Aménagement du Territoire
- Description:
  - Planifie l’urbanisme et l’aménagement du territoire.
  - Instruis les autorisations de bâtir et les projets urbains.

### Social

- Poste principaux:
  - Chef de Service Social
  - Assistant Social
- Description:
  - Organise les politiques sociales et l’accompagnement des publics.

### Culture

- Poste principaux:
  - Chef de Service Culturel
  - Animateur Culturel
- Description:
  - Anime la vie culturelle de la commune.
  - Gère les événements, équipements et actions culturelles.

### Environnement

- Poste principaux:
  - Chef de Service Environnement
  - Responsable Propreté
  - Agent Environnement
- Description:
  - Supervise la propreté, la collecte, la gestion des déchets et la protection de l’environnement.

### Voirie

- Poste principaux:
  - Chef de Service Voirie
  - Agent Voirie
- Description:
  - Maintient les voies, les infrastructures routières et l’espace public.

### Travaux

- Poste principaux:
  - Chef de Service Travaux
  - Conducteur de Travaux
- Description:
  - Organise les chantiers et la réalisation des travaux publics.

### Eau et Assainissement

- Poste principaux:
  - Chef de Service Eau et Assainissement
  - Technicien Eau
  - Agent Eau
- Description:
  - Gère les réseaux d’eau potable, assainissement et services connexes.

### Marchés Publics

- Poste principaux:
  - Chef de Service Marchés Publics
  - Responsable Approvisionnement
- Description:
  - Organise les achats, les marchés publics et les approvisionnements.

### Proximité

- Poste principaux:
  - Responsable de Secteur
  - Chef de Quartier
  - Délégué Municipal
- Description:
  - Assure la relation de proximité avec les habitants.
  - Gère les services de quartier et le lien avec la population.

### Sécurité

- Poste principaux:
  - Chef de Sécurité
  - Gardien
  - Agent de Sécurité
- Description:
  - Veille à la sécurité et à la surveillance des installations communales.

### Transport

- Poste principaux:
  - Chef de Service Transport
  - Chauffeur
- Description:
  - Organise les déplacements officiels et la gestion des transports internes.

## 2. Rôles et responsabilités

### Maire

- Département: Direction
- Groupes de sécurité: `group_admin_portail`
- Capacités:
  - Administration du portail municipal.
  - Prise de décisions stratégiques.
  - Supervision des services et des autorisations.

### Adjoint au Maire

- Département: Direction
- Groupes de sécurité: `group_admin_portail`
- Capacités:
  - Support du Maire.
  - Participation aux décisions et au pilotage des services.

### Secrétaire Général

- Département: Administration
- Groupes de sécurité: `group_admin_portail`
- Capacités:
  - Coordination administrative.
  - Suivi de la documentation et des procédures internes.

### Chef de Cabinet

- Département: Direction
- Groupes de sécurité: `group_admin_portail`
- Capacités:
  - Coordination du cabinet du Maire.
  - Gestion des plannings et des relations institutionnelles.

### Chef de Service Administratif

- Département: Administration
- Groupes de sécurité: `group_agent_general`, `group_admin_portail`
- Capacités:
  - Supervision des agents administratifs.
  - Gestion administrative et contrôle de procédures.

### Agent Administratif

- Département: Administration
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Tâches administratives quotidiennes.
  - Gestion de dossiers et de courriers.

### Responsable Affaires Juridiques

- Département: Juridique
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Conseil juridique.
  - Vérification de conformité et gestion de contentieux.

### Responsable Ressources Humaines

- Département: Ressources Humaines
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Gestion du personnel, paie et carrière.
  - Recrutement et relations sociales.

### Chef de Service Financier

- Département: Finance
- Groupes de sécurité: `group_agent_general`, `group_agent_gestion_budget`
- Capacités:
  - Pilotage financier.
  - Suivi budgétaire et trésorerie.

### Comptable

- Département: Comptabilité
- Groupes de sécurité: `group_agent_general`, `group_agent_gestion_budget`
- Capacités:
  - Tenue de la comptabilité.
  - Établissement des états financiers.

### Trésorier

- Département: Finance
- Groupes de sécurité: `group_agent_general`, `group_agent_gestion_budget`
- Capacités:
  - Gestion des liquidités.
  - Paiements et encaissements.

### Responsable Budget

- Département: Budget
- Groupes de sécurité: `group_agent_general`, `group_agent_gestion_budget`
- Capacités:
  - Élaboration et suivi du budget.
  - Analyse des prévisions.

### Chef de Service Technique

- Département: Technique
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Supervision des services techniques.
  - Coordination des chantiers et infrastructures.

### Ingénieur

- Département: Technique
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Études techniques.
  - Conception et suivi de projets.

### Technicien Supérieur

- Département: Technique
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Support technique avancé.
  - Mise en œuvre des travaux.

### Technicien

- Département: Technique
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Maintenance et intervention opérationnelle.

### Agent Technique

- Département: Technique
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Travaux techniques de terrain.

### Chef de Service Urbanisme

- Département: Urbanisme
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Pilotage du service urbanisme.
  - Instruction des demandes de bâtir et d’aménagement.

### Architecte

- Département: Urbanisme
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Études architecturales.
  - Conseil sur les projets de construction.

### Urbaniste

- Département: Urbanisme
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Aménagement du territoire.
  - Planification urbaine.

### Responsable Aménagement du Territoire

- Département: Urbanisme
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Coordination des politiques d’aménagement.

### Chef de Service Social

- Département: Social
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Pilotage des actions sociales.

### Assistant Social

- Département: Social
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Accompagnement social des habitants.

### Chef de Service Culturel

- Département: Culture
- Groupes de sécurité: `group_agent_general`, `group_agent_editeur`
- Capacités:
  - Animation culturelle.
  - Gestion de contenu et communication culturelle.

### Animateur Culturel

- Département: Culture
- Groupes de sécurité: `group_agent_general`, `group_agent_editeur`
- Capacités:
  - Organisation d’événements culturels.
  - Publication de contenus culturels.

### Chef de Service Environnement

- Département: Environnement
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Pilotage des actions environnementales.

### Responsable Propreté

- Département: Environnement
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Gestion de la propreté urbaine.

### Agent Environnement

- Département: Environnement
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Intervention sur les sujets environnementaux.

### Chef de Service Voirie

- Département: Voirie
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Supervision de la voirie et de l’entretien des routes.

### Chef de Service Travaux

- Département: Travaux
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Coordination des services travaux.

### Conducteur de Travaux

- Département: Travaux
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Suivi de chantiers.

### Agent Voirie

- Département: Voirie
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Maintenance de la voirie sur le terrain.

### Chef de Service Eau et Assainissement

- Département: Eau et Assainissement
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Gestion des réseaux d’eau et d’assainissement.

### Technicien Eau

- Département: Eau et Assainissement
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Intervention technique sur le réseau.

### Agent Eau

- Département: Eau et Assainissement
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Travaux d’exploitation et maintenance.

### Chef de Service Marchés Publics

- Département: Marchés Publics
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Organisation des appels d’offres et marchés publics.

### Responsable Approvisionnement

- Département: Marchés Publics
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Gestion des achats et des approvisionnements.

### Responsable de Secteur

- Département: Proximité
- Groupes de sécurité: `group_agent_general`, `group_agent_gestion_eservices`
- Capacités:
  - Relation de proximité avec les habitants.
  - Coordination des services numériques de quartier.

### Chef de Quartier

- Département: Proximité
- Groupes de sécurité: `group_agent_general`, `group_agent_gestion_eservices`
- Capacités:
  - Animation locale et lien social.

### Délégué Municipal

- Département: Proximité
- Groupes de sécurité: `group_agent_general`, `group_agent_gestion_eservices`
- Capacités:
  - Représentation et médiation de quartier.

### Chef de Sécurité

- Département: Sécurité
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Supervision de la sécurité des bâtiments et du personnel.

### Gardien

- Département: Sécurité
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Surveillance et gardiennage.

### Agent de Sécurité

- Département: Sécurité
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Protection et rondes.

### Chef de Service Transport

- Département: Transport
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Organisation des déplacements et du parc véhicules.

### Chauffeur

- Département: Transport
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Conduite des véhicules officiels.

### Membre du Conseil Municipal

- Département: Direction
- Groupes de sécurité: `group_agent_conseil`
- Capacités:
  - Participation aux décisions du conseil.
  - Examen des dossiers de la commune.

### Autre (préciser)

- Département: variable
- Groupes de sécurité: `group_agent_general`
- Capacités:
  - Fonction personnalisée selon le métier.

## 3. Groupes de sécurité et capacités

### `group_portail_citoyen`

- Nom: Citoyen
- Type: utilisateur externe du portail
- Capacités principales:
  - Accéder au portail citoyen.
  - Soumettre des plaintes, demandes et autorisations.
  - Suivre l’état de ses propres dossiers.

### `group_portail_association`

- Nom: Association Civile
- Type: utilisateur externe du portail
- Implique: `group_portail_citoyen`
- Capacités principales:
  - Tous les droits du citoyen.
  - Accès à des champs spécifiques aux associations.

### `group_portail_partenaire`

- Nom: Partenaire Institutionnel
- Type: utilisateur externe du portail
- Implique: `base.group_portal`
- Capacités principales:
  - Accès aux services partenaires.
  - Soumission et suivi de dossiers institutionnels.

### `group_agent_general`

- Nom: Agent Municipal
- Type: employé interne
- Implique: `base.group_user`
- Capacités principales:
  - Accès aux fonctionnalités internes.
  - Gestion de dossiers citoyens et suivi opérationnel.

### `group_agent_gestion_eservices`

- Nom: Gestionnaire E‑Services
- Implique: `group_agent_general`
- Capacités principales:
  - Gestion des services numériques.
  - Publication et configuration du portail digital.

### `group_agent_gestion_budget`

- Nom: Gestionnaire Budget & Finances
- Implique: `group_agent_general`
- Capacités principales:
  - Accès aux fonctions budgetaires et financières.
  - Pilotage des dépenses et des recettes.

### `group_agent_conseil`

- Nom: Membre Conseil Municipal
- Implique: `group_agent_general`
- Capacités principales:
  - Participation au conseil municipal.
  - Lecture et validation de dossiers.

### `group_agent_editeur`

- Nom: Éditeur de Contenu
- Implique: `group_agent_general`
- Capacités principales:
  - Gestion du contenu web.
  - Publication d’informations et documents.

### `group_admin_portail`

- Nom: Administrateur Portail
- Implique: `base.group_erp_manager`
- Capacités principales:
  - Administration du portail et des utilisateurs.
  - Configuration des accès et droits portails.

### `group_admin_systeme`

- Nom: Administrateur Système
- Implique: `base.group_system`
- Capacités principales:
  - Accès aux réglages système.
  - Gestion technique et maintenance du serveur Odoo.

## 4. Correspondance rôle → groupe

- Les postes stratégiques (`maire`, `adjoint_maire`, `secretaire_general`, `chef_cabinet`) sont liés au groupe `group_admin_portail`.
- Les postes administratifs et techniques standards sont liés à `group_agent_general`.
- Les postes financiers et budgétaires ajoutent `group_agent_gestion_budget`.
- Les postes de proximité et e-services ajoutent `group_agent_gestion_eservices`.
- Les postes de contenu culturel ajoutent `group_agent_editeur`.
- Les membres du conseil ont `group_agent_conseil`.

## 5. Bonnes pratiques

- Affecter un rôle (`agent_job_id`) et un département (`agent_department`) cohérents.
- Le module valide automatiquement que le rôle est compatible avec le département.
- L’appartenance à un groupe se fait automatiquement selon le rôle et le type d’utilisateur.
- Les groupes plus spécialisés héritent des droits des groupes généraux via `implied_ids`.

## 6. Notes techniques

- Les postes sont normalisés avec `portal_role_key` dans `hr.job`.
- La validation de compatibilité métier est définie dans `models/res_users.py`.
- Les groupes de sécurité sont définis dans `security/security_groups.xml`.
- Les départements sont définis dans `data/departments_data.xml`.
- Les rôles sont initialisés dans `data/jobs_data.xml`.
