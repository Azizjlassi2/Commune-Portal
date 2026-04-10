# Mécanisme de Gestion des États - Commune Portal

## Vue d'ensemble

Le module Commune Portal implémente un système de gestion d'états robuste pour les documents citoyens (plaintes et autorisations). Ce système garantit que les transitions d'état sont valides et cohérentes avec les règles métier.

## Architecture de la Machine d'États

### 1. **Plainte / Réclamation (CommuneComplaint)**

#### Diagramme d'État

```
[Brouillon] → [Soumis] → [Reçu] → [En Traitement] → [Résolu]
                  ↓         ↓          ↓
               [Rejeté] [Rejeté]   [Rejeté]
                  ↓         ↓          ↓
              [Annulé] [Annulé]   (Terminal)
```

#### Transitions Autorisées

| État Actuel    | États Autorisés       | Conditions                          |
|----------------|----------------------|-------------------------------------|
| Brouillon      | Soumis, Annulé       | Création automatique → Soumis      |
| Soumis         | Reçu, Rejeté, Annulé | Validation par agent               |
| Reçu           | En Traitement, Rejeté, Annulé | Assignation et validation      |
| En Traitement  | Résolu, Rejeté       | Réponse fournie (requis)           |
| Résolu         | (Terminal)           | Aucune transition                  |
| Rejeté         | (Terminal)           | Aucune transition                  |
| Annulé         | (Terminal)           | Aucune transition                  |

#### Validations d'État

```
action_receive()
- Transition: Soumis → Reçu
- Conditions: Aucune
- Effets secondaires:
  * Enregistre la date de réception
  * Crée une activité pour traitement
  * Envoie notification au citoyen

action_start()
- Transition: Reçu → En Traitement
- Conditions: assigned_to != null (doit être assignée)
- Effets secondaires:
  * Enregistre qui a démarré le traitement
  * Enregistre la date de démarrage
  * Met à jour l'historique

action_resolve()
- Transition: En Traitement → Résolu
- Conditions: response != null (réponse obligatoire)
- Effets secondaires:
  * Enregistre la date de résolution
  * Enregistre la date de réponse
  * Notifie le citoyen
  * Archive le dossier

action_reject()
- Transition: Soumis/Reçu/En Traitement → Rejeté
- Conditions: response != null (justification obligatoire)
- Effets secondaires:
  * Enregistre le motif du rejet
  * Notifie le citoyen du rejet
  * Archive le dossier
```

### 2. **Autorisation de Bâtir (CommuneAuthorization)**

#### Diagramme d'État

```
[Brouillon] → [Soumis] → [Reçu] → [En Commission] → [Approuvé]
                 ↓        ↓           ↓
              [Rejeté] [Rejeté]    [Rejeté]
                 ↓        ↓           ↓
              [Annulé] [Annulé]    (Terminal)
```

#### Transitions Autorisées

| État Actuel    | États Autorisés           | Conditions                        |
|----------------|---------------------------|-----------------------------------|
| Brouillon      | Soumis, Annulé           | Création automatique → Soumis    |
| Soumis         | Reçu, Rejeté, Annulé     | Validation par administration    |
| Reçu           | Commission_Review, Rejeté, Annulé | Envoi en commission            |
| En Commission  | Approuvé, Rejeté         | Évaluation par commission        |
| Approuvé       | (Terminal)               | Aucune transition                |
| Rejeté         | (Terminal)               | Aucune transition                |
| Annulé         | (Terminal)               | Aucune transition                |

#### Validations d'État

```
action_receive()
- Transition: Soumis → Reçu
- Conditions: Aucune
- Effets secondaires:
  * Enregistre la date de réception
  * Crée une activité pour examen
  * Notifie le demandeur

action_send_to_commission()
- Transition: Reçu → En Commission
- Conditions: Optionnel: commission_date (auto-remplie si absent)
- Effets secondaires:
  * Enregistre la date d'examen
  * Crée une activité pour la commission
  * Notifie les membres de la commission

action_approve()
- Transition: En Commission → Approuvé
- Conditions: response != null (justification obligatoire)
- Effets secondaires:
  * Enregistre la date d'approbation
  * Notifie le demandeur
  * Prépare la délivrance du permis

action_reject()
- Transition: Soumis/Reçu/En Commission → Rejeté
- Conditions: response != null (motif obligatoire)
- Effets secondaires:
  * Enregistre le motif du rejet
  * Notifie le demandeur
  * Archive le dossier
```

## Champs de Suivi des États

Chaque modèle inclut les champs suivants pour le suivi des transitions:

### Plainte
- `submitted_date`: Datetime - Quand la plainte a été soumise
- `received_date`: Datetime - Quand elle a été reçue
- `started_date`: Datetime - Quand le traitement a commencé
- `resolution_date`: Datetime - Quand elle a été résolue
- `state_changed_by`: Many2one res.users - Qui a effectué le dernier changement
- `state_changed_date`: Datetime - Quand le dernier changement a eu lieu

### Autorisation
- `submitted_date`: Datetime - Quand la demande a été soumise
- `received_date`: Datetime - Quand elle a été reçue
- `reviewed_date`: Datetime - Quand elle a été examinée en commission
- `approved_date`: Datetime - Quand elle a été approuvée
- `state_changed_by`: Many2one res.users - Qui a effectué le dernier changement
- `state_changed_date`: Datetime - Quand le dernier changement a eu lieu

## Énregistrement et Notification

### Journalisation
Chaque changement d'état génère:
1. **Message de notification** dans le thread Chatter avec:
   - L'état actuel
   - Les informations supplémentaires (assignation, dates, motifs)
   - Un timestamp automatique

2. **Activité** créée pour les étapes clés:
   - Réception: "Assigner et traiter cette plainte"
   - Envoi en Commission: "Commission à évaluer cette demande"
   - Autres transitions: suivi selon le contexte

3. **Historique tamponné** via:
   - Champ `state_changed_by`: identité du changement
   - Champ `state_changed_date`: horodatage
   - Tracking Odoo natif sur tous les champs importants

### Validations Intégrées

```python
# Exception levée si transition invalide
ValidationError("Transition du statut 'X' vers 'Y' non autorisée...")

# Exception levée si conditions non respectées
ValidationError("Veuillez assigner la plainte avant de démarrer...")
ValidationError("Veuillez fournir une réponse avant de résoudre...")
ValidationError("Veuillez fournir un motif avant de rejeter...")
```

## Intégration avec les Groupes de Sécurité

Les transitions d'état sont contrôlées par les groupes de sécurité:

- **Portal User**: Peut soumettre les demandes
- **Chef Service**: Peut recevoir et assigner les plaintes
- **Member Conseil**: Peut examiner les autorisations en commission
- **Maire**: Approbation finale des autorisations

## Exemple d'Utilisation

### Scénario 1: Plainte Classique

```
1. Citoyen soumet une plainte → État: Soumis (automatique)
2. Chef de service reçoit → action_receive() → État: Reçu
3. Chef de service la réassigne → Champ: assigned_to = agent
4. Agent démarre le traitement → action_start() → État: En Traitement
5. Agent fournit une réponse → Champ: response = "..."
6. Agent résout → action_resolve() → État: Résolu
   - Citoyen est notifié
   - Dossier archivé
```

### Scénario 2: Autorisation Approuvée

```
1. Citoyen soumet demande → État: Soumis (automatique)
2. Agent municipal reçoit → action_receive() → État: Reçu
3. Agent envoie en commission → action_send_to_commission() → État: En Commission
4. Commission étudie et prépare réponse
5. Commission approuve → action_approve() État: Approuvé
   - Demandeur est notifié
   - Permis de bâtir généré
```

### Scénario 3: Autorisation Rejetée

```
1. Demande soumise → État: Soumis
2. Agent reçoit → action_receive() → État: Reçu
3. Agent examine et fournit motif rejet
4. Agent rejette → action_reject() État: Rejeté
   - Justification stockée dans 'response'
   - Demandeur notifié du motif
```

## Gestion des Erreurs

### Erreurs Courantes

#### 1. Transition Non Autorisée
```
ValidationError: "Transition du statut 'Brouillon' vers 'Approuvé' non autorisée."
```
**Solution**: Suivre le flux d'état correct

#### 2. Champs Requis Manquants
```
ValidationError: "Veuillez assigner la plainte avant de démarrer le traitement."
ValidationError: "Veuillez fournir une réponse avant de résoudre la plainte."
```
**Solution**: Remplir tous les champs requis avant la transition

#### 3. Permissions Insuffisantes
Géré par les groupes de sécurité - le bouton est caché si l'utilisateur n'a pas les droits

## Diagrammes UML

```
┌─────────────────────────────────────────────┐
│       CommuneBaseDocument (Abstract)         │
├─────────────────────────────────────────────┤
│ - state: Selection                          │
│ - state_changed_by: Many2one               │
│ - state_changed_date: Datetime              │
│                                             │
│ + _check_transition(new_state)              │
│ + _log_state_change(new_state, msg)        │
└─────────────────────────────────────────────┘
        ▲                       ▲
        │                       │
    ┌───┴──────────┐     ┌──────┴──────┐
    │CommuneComplaint   │CommuneAuthorization
    └────────────────┘   └──────────────┘
```

## Bonnes Pratiques

1. **Toujours fournir un contexte** dans les messages d'état:
   ```python
   self._log_state_change('received', "Plainte reçue et enregistrée.")
   ```

2. **Valider avant de changer d'état**:
   ```python
   if not self.response:
       raise ValidationError(_("Réponse obligatoire"))
   ```

3. **Tracer les changements**:
   ```python
   'state_changed_by': self.env.uid,
   'state_changed_date': fields.Datetime.now(),
   ```

4. **Créer des activités** pour les étapes importantes:
   ```python
   self.activity_schedule('mail.mail_activity_data_todo', note='...')
   ```

5. **Notifier les parties prenantes** lors des changements critiques

## Conclusion

Ce système de gestion d'états ensure:
- ✅ Cohérence des transitions
- ✅ Traçabilité complète
- ✅ Validation des conditions
- ✅ Notification automatique
- ✅ Historique tamponné
- ✅ Contrôle d'accès basé sur les rôles
