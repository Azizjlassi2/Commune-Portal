# -*- coding: utf-8 -*-
"""
Workflow Assignment Module
==========================

Gère l'assignation automatique des dossiers aux départements responsables.
Amélioration #9: Routage automatique des dossiers par catégorie/type.
"""

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)



class AssignmentMixin(models.AbstractModel):
    """
    Mixin pour l'assignation automatique des dossiers aux départements.
    """
    _name = 'commune.assignment.mixin'
    _description = 'Mixin pour assignation automatique des dossiers'

    # ============================================================================
    # CHAMPS D'ASSIGNATION (définis UNIQUEMENT ici)
    # ============================================================================

    assigned_department_id = fields.Many2one(
        'hr.department',
        string='Département Responsable',
        tracking=True,
        index=True,
        help="Département responsable du traitement de ce dossier"
    )

    assigned_date = fields.Datetime(
        string="Date d'Assignation",
        default=fields.Datetime.now,
        readonly=True,
        tracking=True,
        help="Date/heure de la dernière assignation"
    )

    assigned_by_user_id = fields.Many2one(
        'res.users',
        string='Assigné par',
        readonly=True,
        default=lambda self: self.env.user,
        tracking=True,
        help="Utilisateur qui a effectué l'assignation"
    )

    assignment_history_ids = fields.One2many(
        'commune.assignment.history',
        'record_id',
        string='Historique des Assignations',
        readonly=True
    )

    # ============================================================================
    # MAPPINGS CATÉGORIE → DÉPARTEMENT (corrigés pour correspondre aux sélections réelles)
    # ============================================================================

    CATEGORY_DEPARTMENT_MAPPING = {
        # Plainte (CommuneComplaint) - champ 'category'
        'voirie': 'Voirie',
        'environnement': 'Environnement',
        'eau': 'Technique',
        'electricite': 'Technique',
        'urbanisme': 'Urbanisme',
        'social': 'Social',
        'autre': 'Administration',

        # Autorisation (CommuneAuthorization) - champ 'authorization_type'
        'batir': 'Urbanisme',
        'renovation': 'Urbanisme',
        'demolition': 'Urbanisme',
        'cloture': 'Urbanisme',

        # Réservation (CommuneReservation) - champ 'reservation_type'
        'salle_fetes': 'Administration',
        'souk_place': 'Administration',
        'autre': 'Administration',

        # Demande information (CommuneInformationRequest) - champ 'information_type'
        'budget': 'Administration',
        'marche_public': 'Administration',
        'conseil_municipal': 'Administration',
        'statistiques': 'Administration',
        'autre': 'Administration',

        # Demande association (CommuneAssociationRequest) - champ 'request_type'
        'subvention': 'Administration',
        'autorisation': 'Administration',
        'salle': 'Administration',
        'autre': 'Administration',
    }

    # ============================================================================
    # MÉTHODE À SURCHARGER PAR LES MODÈLES CONCRETS
    # ============================================================================

    def _get_assignment_key(self):
        """
        Retourne la valeur du champ à utiliser pour l'auto‑assignation.
        À surcharger dans chaque modèle concret.
        Par défaut, essaie de lire 'category' (compatible avec CommuneComplaint).
        """
        return getattr(self, 'category', None)

    # ============================================================================
    # MÉTHODES D'AUTO-ASSIGNATION
    # ============================================================================

    @api.model
    def _get_department_from_category(self, category):
        """Retourne le département correspondant à une catégorie."""
        if not category:
            return self.env['hr.department']

        dept_name = self.CATEGORY_DEPARTMENT_MAPPING.get(category, 'Administration')
        dept = self.env['hr.department'].search([('name', '=', dept_name)], limit=1)
        if not dept:
            dept = self.env['hr.department'].search([('name', 'ilike', dept_name)], limit=1)
        return dept

    def _auto_assign_department(self, key_value=None):
        """
        Auto-assigne le département en fonction de la clé (catégorie/type).
        """
        if key_value is None:
            key_value = self._get_assignment_key()
        if key_value:
            dept = self._get_department_from_category(key_value)
            if dept:
                self.assigned_department_id = dept
                _logger.info("Auto-assignation: %s → %s", self._name, dept.name)

    # ============================================================================
    # RÉASSIGNATION MANUELLE AVEC AUDIT
    # ============================================================================

    def action_reassign_department(self, new_department_id, reason=''):
        """Réassigne le dossier à un autre département avec traçabilité."""
        if not isinstance(new_department_id, int):
            new_department_id = int(new_department_id)

        new_dept = self.env['hr.department'].browse(new_department_id)
        if not new_dept.exists():
            raise ValidationError(_("Département invalide: %s") % new_department_id)

        old_dept = self.assigned_department_id
        old_dept_name = old_dept.name if old_dept else "Aucun"
        new_dept_name = new_dept.name

        # Historique
        self.env['commune.assignment.history'].create({
            'record_id': self.id,
            'record_model': self._name,
            'old_department_id': old_dept.id if old_dept else None,
            'new_department_id': new_dept.id,
            'reason': reason or f"Réassignation de {old_dept_name} à {new_dept_name}",
            'changed_by_user_id': self.env.user.id,
            'changed_date': fields.Datetime.now(),
        })

        self.write({
            'assigned_department_id': new_dept.id,
            'assigned_by_user_id': self.env.user.id,
            'assigned_date': fields.Datetime.now(),
        })

        self.message_post(
            body=_("Réassignée de <b>%s</b> à <b>%s</b>. Raison: %s") % (
                old_dept_name, new_dept_name, reason or "(Non spécifiée)"
            ),
            subtype_xmlid='mail.mt_comment',
        )
        return True

    # ============================================================================
    # VALIDATIONS
    # ============================================================================

    @api.constrains('assigned_department_id')
    def _check_assigned_department(self):
        for record in self:
            if record.assigned_department_id and not record.assigned_department_id.exists():
                raise ValidationError(_("Département assigné invalide pour %s") % record.name)

    # ============================================================================
    # ONCHANGE UNIQUE (déclenché sur tous les champs possibles)
    # ============================================================================

    @api.onchange('category', 'authorization_type', 'reservation_type',
                  'information_type', 'request_type')
    def _onchange_type_auto_assign(self):
        """Déclenche l'auto‑assignation lors du changement du champ pertinent."""
        # Déterminer quel champ a changé (celui qui est présent dans self)
        for field_name in ['category', 'authorization_type', 'reservation_type',
                           'information_type', 'request_type']:
            if hasattr(self, field_name) and field_name in self._fields:
                value = getattr(self, field_name, None)
                if value:
                    self._auto_assign_department(value)
                    break


class AssignmentHistory(models.Model):
    _name = 'commune.assignment.history'
    _description = 'Historique Assignation Dossiers'
    _order = 'changed_date DESC'

    record_id = fields.Integer(string='ID Dossier', required=True)
    record_model = fields.Char(string='Modèle Dossier', required=True)
    record_name = fields.Char(string='Dossier', compute='_compute_record_name')
    old_department_id = fields.Many2one('hr.department', string='Ancien Département')
    new_department_id = fields.Many2one('hr.department', string='Nouveau Département', required=True)
    reason = fields.Text(string='Raison')
    changed_by_user_id = fields.Many2one('res.users', string='Changé par', required=True)
    changed_date = fields.Datetime(string='Date du Changement', required=True)

    @api.depends('record_id', 'record_model')
    def _compute_record_name(self):
        for record in self:
            try:
                doc = self.env[record.record_model].browse(record.record_id)
                record.record_name = doc.name if doc.exists() else 'Supprimé'
            except Exception:
                record.record_name = 'Indisponible'

    def name_get(self):
        result = []
        for record in self:
            name = f"{record.record_name} : {record.old_department_id.name or 'Aucun'} → {record.new_department_id.name}"
            result.append((record.id, name))
        return result