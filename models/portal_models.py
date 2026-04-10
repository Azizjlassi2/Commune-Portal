# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime

# ==================== PLAINTE / RÉCLAMATION ====================
class CommuneComplaint(models.Model):
    _name = 'commune.complaint'
    _description = 'Plainte / Réclamation Citoyen'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'commune.assignment.mixin']
    _order = 'create_date DESC'

    name = fields.Char(string='Référence', readonly=True)
    user_id = fields.Many2one('res.users', string='Citoyen', required=True,
                              default=lambda self: self.env.user, tracking=True)
    citizen_name = fields.Char(related='user_id.name', string='Nom Citoyen', store=True)
    citizen_phone = fields.Char(related='user_id.citizen_phone', string='Téléphone', store=True)
    citizen_email = fields.Char(related='user_id.email', string='Email', store=True)
    
    category = fields.Selection([
        ('voirie', 'Voirie & Espaces Publics'),
        ('environnement', 'Environnement & Propreté'),
        ('eau', 'Eau & Assainissement'),
        ('electricite', 'Électricité & Éclairage'),
        ('urbanisme', 'Urbanisme & Bâtiment'),
        ('social', 'Affaires Sociales'),
        ('autre', 'Autre'),
    ], string='Catégorie', required=True, tracking=True)
    
    subject = fields.Char(string='Objet', required=True, tracking=True)
    description = fields.Text(string='Description', required=True, tracking=True)
    location = fields.Char(string='Localisation')
    attachment_ids = fields.Many2many('ir.attachment', string='Pièces Jointes')
    
    state = fields.Selection([

        ('submitted', 'Soumis'),
        ('received', 'Reçu'),
        ('in_progress', 'En Traitement'),
        ('resolved', 'Résolu'),
        ('rejected', 'Rejeté'),
        ('cancelled', 'Annulé'),
    ], string='Statut', tracking=True)  # default supprimé – géré par create
    
    assigned_to = fields.Many2one('res.users', string='Assigné à', tracking=True)
    
    response = fields.Text(string='Réponse', tracking=True)
    response_date = fields.Datetime(string='Date Réponse')
    resolution_date = fields.Datetime(string='Date Résolution')
    
    submitted_date = fields.Datetime(string='Date Soumission', readonly=True)
    received_date = fields.Datetime(string='Date Réception', readonly=True)
    started_date = fields.Datetime(string='Date Démarrage', readonly=True)
    state_changed_by = fields.Many2one('res.users', string='Dernier Changement Par', readonly=True)
    state_changed_date = fields.Datetime(string='Dernier Changement Le', readonly=True)
    
    STATE_TRANSITIONS = {
        
        'submitted': ['received', 'rejected', 'cancelled'],
        'received': ['in_progress', 'rejected', 'cancelled'],
        'in_progress': ['resolved', 'rejected'],
        'resolved': [],
        'rejected': [],
        'cancelled': [],
    }
    
    @api.model_create_multi
    def create(self, vals_list):

        for vals in vals_list:
            vals['name'] = self.env['ir.sequence'].next_by_code('commune.complaint')
            vals.setdefault('state', 'submitted')
            if vals.get('state') == 'submitted':
                vals['submitted_date'] = fields.Datetime.now()
        return super().create(vals_list)

    def _get_assignment_key(self):
        """Retourne la valeur du champ à utiliser pour l'auto‑assignation (mixin)."""
        return self.category

    def _check_transition(self, new_state):
        allowed_states = self.STATE_TRANSITIONS.get(self.state, [])
        if new_state not in allowed_states:
            raise ValidationError(_(
                "Transition du statut '%s' vers '%s' non autorisée.\n"
                "Transitions valides: %s"
            ) % (
                dict(self._fields['state'].selection).get(self.state, self.state),
                dict(self._fields['state'].selection).get(new_state, new_state),
                ', '.join(dict(self._fields['state'].selection).get(s) for s in allowed_states)
            ))

    def _log_state_change(self, new_state, message=''):
        state_label = dict(self._fields['state'].selection).get(new_state, new_state)
        log_msg = f"Statut changé à: <b>{state_label}</b>"
        if message:
            log_msg += f"<br/>{message}"
        self.message_post(body=log_msg, message_type='notification')

    def action_receive(self):
        self.ensure_one()
        self._check_transition('received')
        self.write({
            'state': 'received',
            'received_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('received', "Plainte reçue et enregistrée.")
        self.activity_schedule('mail.mail_activity_data_todo', note='Assigner et traiter cette plainte')
        
    def action_start(self):
        self.ensure_one()
        self._check_transition('in_progress')
        if not self.assigned_to:
            raise ValidationError(_("Veuillez assigner la plainte avant de démarrer le traitement."))
        self.write({
            'state': 'in_progress',
            'started_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('in_progress', f"Plainte assignée à {self.assigned_to.name}")
        
    def action_resolve(self):
        self.ensure_one()
        self._check_transition('resolved')
        if not self.response:
            raise ValidationError(_("Veuillez fournir une réponse avant de résoudre la plainte."))
        self.write({
            'state': 'resolved',
            'resolution_date': fields.Datetime.now(),
            'response_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('resolved', f"Plainte résolue le {self.resolution_date}")
        
    def action_reject(self):
        self.ensure_one()
        self._check_transition('rejected')
        if not self.response:
            raise ValidationError(_("Veuillez fournir une justification avant de rejeter la plainte."))
        self.write({
            'state': 'rejected',
            'response_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('rejected', "Plainte rejetée")

    def action_cancel(self):
        """Annuler la plainte"""
        self.ensure_one()
        self._check_transition('cancelled')
        self.write({
            'state': 'cancelled',
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('cancelled', "Plainte annulée par l'utilisateur.")
        # Optionnel : annuler les activités en cours
        self.activity_ids.action_cancel()


# ==================== AUTORISATION DE BÂTIR ====================
class CommuneAuthorization(models.Model):
    _name = 'commune.authorization'
    _description = 'Demande d\'Autorisation de Bâtir'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'commune.assignment.mixin']
    _order = 'create_date DESC'

    name = fields.Char(string='Référence', readonly=True)
    user_id = fields.Many2one('res.users', string='Demandeur', required=True,
                              default=lambda self: self.env.user, tracking=True)
    
    authorization_type = fields.Selection([
        ('batir', 'Autorisation de Bâtir'),
        ('renovation', 'Rénovation'),
        ('demolition', 'Démolition'),
        ('cloture', 'Clôture'),
    ], string='Type d\'Autorisation', required=True, tracking=True)
    
    property_address = fields.Char(string='Adresse du Bien', required=True, tracking=True)
    property_area = fields.Float(string='Superficie (m²)')
    property_type = fields.Selection([
        ('maison', 'Maison'),
        ('appartement', 'Appartement'),
        ('local', 'Local Commercial'),
        ('terrain', 'Terrain'),
        ('autre', 'Autre'),
    ], string='Type de Bien')
    
    attachment_ids = fields.Many2many('ir.attachment', string='Pièces Jointes')
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('submitted', 'Soumis'),
        ('received', 'Reçu'),
        ('commission_review', 'En Commission'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
        ('cancelled', 'Annulé'),
    ], string='Statut', tracking=True)
    
    commission_date = fields.Datetime(string='Date Commission')
    response = fields.Text(string='Réponse')
    response_date = fields.Datetime(string='Date Réponse')
    
    submitted_date = fields.Datetime(string='Date Soumission', readonly=True)
    received_date = fields.Datetime(string='Date Réception', readonly=True)
    reviewed_date = fields.Datetime(string='Date Commission', readonly=True)
    approved_date = fields.Datetime(string='Date Approbation', readonly=True)
    state_changed_by = fields.Many2one('res.users', string='Dernier Changement Par', readonly=True)
    state_changed_date = fields.Datetime(string='Dernier Changement Le', readonly=True)
    
    STATE_TRANSITIONS = {
        'draft': ['submitted', 'cancelled'],
        'submitted': ['received', 'rejected', 'cancelled'],
        'received': ['commission_review', 'rejected', 'cancelled'],
        'commission_review': ['approved', 'rejected'],
        'approved': [],
        'rejected': [],
        'cancelled': [],
    }
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['name'] = self.env['ir.sequence'].next_by_code('commune.authorization')
            vals.setdefault('state', 'submitted')
            if vals.get('state') == 'submitted':
                vals['submitted_date'] = fields.Datetime.now()
        return super().create(vals_list)

    def _get_assignment_key(self):
        return self.authorization_type

    def _check_transition(self, new_state):
        allowed_states = self.STATE_TRANSITIONS.get(self.state, [])
        if new_state not in allowed_states:
            raise ValidationError(_(
                "Transition du statut '%s' vers '%s' non autorisée.\n"
                "Transitions valides: %s"
            ) % (
                dict(self._fields['state'].selection).get(self.state, self.state),
                dict(self._fields['state'].selection).get(new_state, new_state),
                ', '.join(dict(self._fields['state'].selection).get(s) for s in allowed_states)
            ))

    def _log_state_change(self, new_state, message=''):
        state_label = dict(self._fields['state'].selection).get(new_state, new_state)
        log_msg = f"Statut changé à: <b>{state_label}</b>"
        if message:
            log_msg += f"<br/>{message}"
        self.message_post(body=log_msg, message_type='notification')

    def action_receive(self):
        self.ensure_one()
        self._check_transition('received')
        self.write({
            'state': 'received',
            'received_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('received', "Demande reçue et enregistrée.")
        self.activity_schedule('mail.mail_activity_data_todo', note='Examiner et traiter cette demande')

    def action_send_to_commission(self):
        self.ensure_one()
        self._check_transition('commission_review')
        if not self.commission_date:
            self.commission_date = fields.Datetime.now()
        self.write({
            'state': 'commission_review',
            'reviewed_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('commission_review', f"Examen en commission pour le {self.commission_date}")
        self.activity_schedule('mail.mail_activity_data_todo', note='Commission à évaluer cette demande')

    def action_approve(self):
        self.ensure_one()
        self._check_transition('approved')
        if not self.response:
            raise ValidationError(_("Veuillez fournir une réponse avant d'approuver."))
        self.write({
            'state': 'approved',
            'approved_date': fields.Datetime.now(),
            'response_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('approved', f"Demande approuvée le {self.approved_date}")

    def action_reject(self):
        self.ensure_one()
        self._check_transition('rejected')
        if not self.response:
            raise ValidationError(_("Veuillez fournir un motif avant de rejeter."))
        self.write({
            'state': 'rejected',
            'response_date': fields.Datetime.now(),
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('rejected', "Demande rejetée")
    def action_cancel(self):
        """Annuler la demande d'autorisation"""
        self.ensure_one()
        self._check_transition('cancelled')
        self.write({
            'state': 'cancelled',
            'state_changed_by': self.env.uid,
            'state_changed_date': fields.Datetime.now(),
        })
        self._log_state_change('cancelled', "Demande d'autorisation annulée par l'utilisateur.")
        # Optionnel : annuler les activités en cours
        self.activity_ids.action_cancel()


# ==================== RÉSERVATION ====================
class CommuneReservation(models.Model):
    _name = 'commune.reservation'
    _description = 'Réservation (Salle des Fêtes, Souk)'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'commune.assignment.mixin']
    _order = 'reservation_date DESC'

    name = fields.Char(string='Référence', required=True, readonly=True,
                       default=lambda self: _('Nouveau'))
    user_id = fields.Many2one('res.users', string='Réservant', required=True,
                              default=lambda self: self.env.user, tracking=True)
    
    reservation_type = fields.Selection([
        ('salle_fetes', 'Salle des Fêtes'),
        ('souk_place', 'Place au Souk'),
        ('autre', 'Autre Infrastructure'),
    ], string='Type de Réservation', required=True, tracking=True)
    
    reservation_date = fields.Datetime(string='Date de Réservation', required=True, tracking=True)
    reservation_end_date = fields.Datetime(string='Date de Fin')
    number_of_people = fields.Integer(string='Nombre de Personnes')
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('submitted', 'Soumis'),
        ('confirmed', 'Confirmé'),
        ('cancelled', 'Annulé'),
    ], string='Statut', tracking=True)
    
    notes = fields.Text(string='Notes')
    
    @api.model
    def create(self, vals):
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('commune.reservation') or _('Nouveau')
        return super(CommuneReservation, self).create(vals)

    def _get_assignment_key(self):
        return self.reservation_type


# ==================== DEMANDE D'ACCÈS À L'INFORMATION ====================
class CommuneInformationRequest(models.Model):
    _name = 'commune.information.request'
    _description = 'Demande d\'Accès à l\'Information'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'commune.assignment.mixin']
    _order = 'create_date DESC'

    name = fields.Char(string='Référence', required=True, readonly=True,
                       default=lambda self: _('Nouveau'))
    user_id = fields.Many2one('res.users', string='Demandeur', required=True,
                              default=lambda self: self.env.user, tracking=True)
    
    information_type = fields.Selection([
        ('budget', 'Budget'),
        ('marche_public', 'Marché Public'),
        ('conseil_municipal', 'Conseil Municipal'),
        ('statistiques', 'Statistiques'),
        ('autre', 'Autre'),
    ], string='Type d\'Information', required=True, tracking=True)
    
    description = fields.Text(string='Description de la Demande', required=True, tracking=True)
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('submitted', 'Soumis'),
        ('received', 'Reçu'),
        ('in_progress', 'En Traitement'),
        ('delivered', 'Délivré'),
        ('rejected', 'Rejeté'),
    ], string='Statut', tracking=True)
    
    response = fields.Text(string='Réponse')
    response_attachment_ids = fields.Many2many('ir.attachment', string='Documents Réponse')
    
    @api.model
    def create(self, vals):
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('commune.information.request') or _('Nouveau')
        return super(CommuneInformationRequest, self).create(vals)

    def _get_assignment_key(self):
        return self.information_type


# ==================== BUDGET ====================
class CommuneBudget(models.Model):
    _name = 'commune.budget'
    _description = 'Budget Communal'
    _order = 'year DESC'

    name = fields.Char(string='Référence', required=True)
    year = fields.Integer(string='Année', required=True)
    
    budget_type = fields.Selection([
        ('fonctionnement', 'Fonctionnement'),
        ('investissement', 'Investissement'),
    ], string='Type de Budget', required=True)
    
    prevision = fields.Monetary(string='Prévision', currency_field='currency_id')
    realisation = fields.Monetary(string='Réalisation', currency_field='currency_id')
    execution_rate = fields.Float(string='Taux d\'Exécution (%)', compute='_compute_execution_rate', store=True)
    
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    published = fields.Boolean(string='Publié', default=False)
    publication_date = fields.Datetime(string='Date Publication')
    
    attachment_ids = fields.Many2many('ir.attachment', string='Documents')
    
    @api.depends('prevision', 'realisation')
    def _compute_execution_rate(self):
        for record in self:
            if record.prevision > 0:
                record.execution_rate = (record.realisation / record.prevision) * 100
            else:
                record.execution_rate = 0.0

    def action_publish(self):
        self.write({
            'published': True,
            'publication_date': fields.Datetime.now(),
        })

    def action_unpublish(self):
        self.write({
            'published': False,
            'publication_date': False,
        })


# ==================== ASSOCIATION ====================
class CommuneAssociation(models.Model):
    _name = 'commune.association'
    _description = 'Association de la Société Civile'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nom Association', required=True, tracking=True)
    user_id = fields.Many2one('res.users', string='Utilisateur', required=True, tracking=True)
    
    matricule = fields.Char(string='Matricule', required=True, tracking=True)
    authorization_number = fields.Char(string="N° Autorisation", tracking=True)
    authorization_date = fields.Date(string='Date Autorisation', tracking=True)
    
    domain = fields.Char(string="Domaine d'Intérêt", tracking=True)
    address = fields.Text(string='Adresse', tracking=True)
    email = fields.Char(string='Email', tracking=True)
    phone = fields.Char(string='Téléphone', tracking=True)
    
    president = fields.Char(string='Président', tracking=True)
    president_phone = fields.Char(string='Téléphone Président', tracking=True)
    
    interlocutor = fields.Char(string='Interlocuteur', tracking=True)
    interlocutor_function = fields.Char(string='Fonction Interlocuteur', tracking=True)
    interlocutor_phone = fields.Char(string='Téléphone Interlocuteur', tracking=True)
    
    members_count = fields.Integer(string='Nombre de Membres', tracking=True)
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('pending', 'En Attente Validation'),
        ('validated', 'Validé'),
        ('rejected', 'Rejeté'),
    ], string='Statut', default='draft', tracking=True)
    
    published = fields.Boolean(string='Publié dans l\'Annuaire', default=False, tracking=True)


# ==================== DEMANDE ASSOCIATION ====================
class CommuneAssociationRequest(models.Model):
    _name = 'commune.association.request'
    _description = 'Demande d\'Association'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'commune.assignment.mixin']
    _order = 'create_date DESC'

    name = fields.Char(string='Référence', required=True, readonly=True,
                       default=lambda self: _('Nouveau'))
    association_id = fields.Many2one('commune.association', string='Association', required=True, tracking=True)
    user_id = fields.Many2one('res.users', string='Utilisateur', related='association_id.user_id', store=True)
    
    request_type = fields.Selection([
        ('subvention', 'Demande de Subvention'),
        ('autorisation', 'Demande d\'Autorisation'),
        ('salle', 'Réservation de Salle'),
        ('autre', 'Autre'),
    ], string='Type de Demande', required=True, tracking=True)
    
    description = fields.Text(string='Description', required=True, tracking=True)
    attachment_ids = fields.Many2many('ir.attachment', string='Pièces Jointes')
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('submitted', 'Soumis'),
        ('received', 'Reçu'),
        ('in_progress', 'En Traitement'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
    ], string='Statut', tracking=True)
    
    response = fields.Text(string='Réponse', tracking=True)
    response_date = fields.Datetime(string='Date Réponse')
    
    @api.model
    def create(self, vals):
        if vals.get('name', _('Nouveau')) == _('Nouveau'):
            vals['name'] = self.env['ir.sequence'].next_by_code('commune.association.request') or _('Nouveau')
        return super(CommuneAssociationRequest, self).create(vals)

    def _get_assignment_key(self):
        return self.request_type


# ==================== CONSULTATION PUBLIQUE ====================
class CommuneConsultation(models.Model):
    _name = 'commune.consultation'
    _description = 'Consultation Publique'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Titre', required=True, tracking=True)
    description = fields.Text(string='Description', required=True)
    
    start_date = fields.Datetime(string='Date Début', required=True, tracking=True)
    end_date = fields.Datetime(string='Date Fin', required=True, tracking=True)
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('published', 'Publiée'),
        ('closed', 'Clôturée'),
    ], string='Statut', default='draft', tracking=True)
    
    participation_count = fields.Integer(string='Nombre de Participations', 
                                         compute='_compute_participation_count')
    
    published = fields.Boolean(string='Publié', default=False)
    
    def _compute_participation_count(self):
        for record in self:
            record.participation_count = self.env['commune.consultation.participation'].search_count(
                [('consultation_id', '=', record.id)]
            )


# ==================== PARTICIPATION CONSULTATION ====================
class CommuneConsultationParticipation(models.Model):
    _name = 'commune.consultation.participation'
    _description = 'Participation à une Consultation'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    consultation_id = fields.Many2one('commune.consultation', string='Consultation', required=True, ondelete='cascade')
    user_id = fields.Many2one('res.users', string='Citoyen', required=True, tracking=True)
    contribution = fields.Text(string='Contribution', required=True, tracking=True)
    create_date = fields.Datetime(string='Date de Participation', readonly=True)


# ==================== RÉUNION CONSEIL MUNICIPAL ====================
class CommuneCouncilMeeting(models.Model):
    _name = 'commune.council.meeting'
    _description = 'Réunion du Conseil Municipal'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'meeting_date DESC'

    name = fields.Char(string='Titre', required=True, tracking=True)
    meeting_date = fields.Datetime(string='Date de la Réunion', required=True, tracking=True)
    location = fields.Char(string='Lieu', tracking=True)
    
    agenda = fields.Text(string='Ordre du Jour', tracking=True)
    pv_attachment = fields.Many2one('ir.attachment', string='PV (Procès-Verbal)', tracking=True)
    
    state = fields.Selection([
        ('planned', 'Planifié'),
        ('held', 'Tenue'),
        ('published', 'PV Publié'),
    ], string='Statut', default='planned', tracking=True)
    
    published = fields.Boolean(string='Publié', default=False, tracking=True)
    
    member_ids = fields.Many2many('res.users', string='Membres du Conseil')


# ==================== DONNÉES PUBLIQUES (WEB SERVICES) ====================
class CommunePublicData(models.Model):
    _name = 'commune.public.data'
    _description = 'Données Publiques pour Web Services'
    _order = 'create_date DESC'

    name = fields.Char(string='Titre', required=True)
    data_type = fields.Selection([
        ('budget', 'Budget'),
        ('statistics', 'Statistiques'),
        ('pic_pai', 'PIC/PAI'),
        ('market', 'Marchés Publics'),
        ('map', 'Données Cartographiques'),
    ], string='Type de Données', required=True)
    
    data_json = fields.Text(string='Données JSON')
    data_xml = fields.Text(string='Données XML')
    
    published = fields.Boolean(string='Publié', default=False)
    publication_date = fields.Datetime(string='Date Publication')
    
    api_enabled = fields.Boolean(string='Accessible via API', default=True)


# ==================== ACTUALITÉS ====================
class CommuneNews(models.Model):
    _name = 'commune.news'
    _description = 'Actualités de la Commune'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date DESC'

    name = fields.Char(string='Titre', required=True, tracking=True)
    content = fields.Html(string='Contenu', required=True, tracking=True)
    
    category = fields.Selection([
        ('general', 'Général'),
        ('evenement', 'Événement'),
        ('conseil', 'Conseil Municipal'),
        ('projet', 'Projets'),
        ('autre', 'Autre'),
    ], string='Catégorie', default='general', tracking=True)
    
    image = fields.Binary(string='Image', attachment=True)
    attachment_ids = fields.Many2many('ir.attachment', string='Pièces Jointes')
    
    author_id = fields.Many2one('res.users', string='Auteur', default=lambda self: self.env.user, tracking=True)
    publish_date = fields.Datetime(string='Date de Publication', tracking=True)
    
    view_count = fields.Integer(string='Nombre de Vues', default=0)
    share_count = fields.Integer(string='Nombre de Partages', default=0)
    
    tag_ids = fields.Many2many('commune.news.tag', string='Tags')
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('published', 'Publié'),
        ('archived', 'Archivé'),
    ], string='Statut', default='draft', tracking=True)
    
    published = fields.Boolean(string='Publié sur le Portail', default=False, tracking=True)
    
    def action_publish(self):
        self.write({'state': 'published', 'published': True, 'publish_date': fields.Datetime.now()})
    
    def action_draft(self):
        self.write({'state': 'draft', 'published': False})
    
    def action_archive(self):
        self.write({'state': 'archived', 'published': False})


# ==================== TAGS ACTUALITÉS ====================
class CommuneNewsTag(models.Model):
    _name = 'commune.news.tag'
    _description = 'Tags pour Actualités'

    name = fields.Char(string='Nom', required=True)
    color = fields.Integer(string='Couleur')


# ==================== ÉVÉNEMENTS ====================
class CommuneEvent(models.Model):
    _name = 'commune.event'
    _description = 'Événements de la Commune'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'event_date DESC'

    name = fields.Char(string='Titre', required=True, tracking=True)
    description = fields.Html(string='Description', required=True)
    
    event_date = fields.Datetime(string='Date de l\'Événement', required=True, tracking=True)
    event_end_date = fields.Datetime(string='Date de Fin')
    location = fields.Char(string='Lieu', tracking=True)
    
    image = fields.Binary(string='Image', attachment=True)
    attachment_ids = fields.Many2many('ir.attachment', string='Pièces Jointes')
    
    category = fields.Selection([
        ('culturel', 'Culturel'),
        ('sportif', 'Sportif'),
        ('social', 'Social'),
        ('reunion', 'Réunion'),
        ('autre', 'Autre'),
    ], string='Catégorie', default='autre', tracking=True)
    
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('published', 'Publié'),
        ('done', 'Terminé'),
        ('cancelled', 'Annulé'),
    ], string='Statut', default='draft', tracking=True)
    
    published = fields.Boolean(string='Publié sur le Portail', default=False, tracking=True)
    
    def action_publish(self):
        self.write({'state': 'published', 'published': True})
    
    def action_done(self):
        self.write({'state': 'done'})


# ==================== CONTACTS ====================
class CommuneContact(models.Model):
    _name = 'commune.contact'
    _description = 'Contacts de la Commune'
    _order = 'name'

    name = fields.Char(string='Nom', required=True)
    type = fields.Selection([
        ('service', 'Service Municipal'),
        ('urgence', 'Contact d\'Urgence'),
        ('etablissement', 'Établissement'),
        ('autre', 'Autre'),
    ], string='Type', required=True, default='service')
    
    phone = fields.Char(string='Téléphone')
    mobile = fields.Char(string='Mobile')
    fax = fields.Char(string='Fax')
    email = fields.Char(string='Email')
    address = fields.Text(string='Adresse')
    
    department = fields.Char(string='Département/Service')
    position = fields.Char(string='Poste/Fonction')
    
    opening_hours = fields.Text(string='Horaires d\'Ouverture')
    website = fields.Char(string='Site Web')
    
    published = fields.Boolean(string='Publié', default=True)
    active = fields.Boolean(string='Actif', default=True)


# ==================== ORGANISATION (SERVICES/DÉPARTEMENTS) ====================
class CommuneOrganization(models.Model):
    _name = 'commune.organization'
    _description = 'Organisation de la Commune'
    _order = 'sequence, name'

    name = fields.Char(string='Nom du Service', required=True)
    code = fields.Char(string='Code', required=True)
    
    parent_id = fields.Many2one('commune.organization', string='Service Parent', ondelete='restrict')
    child_ids = fields.One2many('commune.organization', 'parent_id', string='Services Enfants')
    
    sequence = fields.Integer(string='Séquence', default=10)
    description = fields.Text(string='Description des Tâches')
    
    manager_id = fields.Many2one('hr.employee', string='Responsable')
    employee_ids = fields.Many2many('hr.employee', string='Employés')
    
    phone = fields.Char(string='Téléphone')
    email = fields.Char(string='Email')
    location = fields.Char(string='Localisation/Bureau')
    
    published = fields.Boolean(string='Publié dans l\'Organigramme', default=True)
    active = fields.Boolean(string='Actif', default=True)