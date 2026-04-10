# -*- coding: utf-8 -*-
from odoo import models, api

class PortalDepartmentManager(models.AbstractModel):
    """
    Modèle de gestion des départements municipaux pour le portail de la commune.
    Ce modèle est conçu pour être utilisé comme un service d'initialisation des départements de base dans le module HR d'Odoo.
    """
    _name = 'portal.department.manager'
    _description = 'Gestionnaire des départements du portail'

    @api.model
    def init_departments(self):
        """Initialise les départements municipaux de base"""
        departments_data = [
            {'name': 'Direction', 'xml_id': 'dept_direction'},
            {'name': 'Administration', 'xml_id': 'dept_administration'},
            {'name': 'Juridique', 'xml_id': 'dept_juridique'},
            {'name': 'Ressources Humaines', 'xml_id': 'dept_rh'},
            {'name': 'Finance', 'xml_id': 'dept_finance'},
            {'name': 'Comptabilité', 'xml_id': 'dept_comptabilite'},
            {'name': 'Budget', 'xml_id': 'dept_budget'},
            {'name': 'Technique', 'xml_id': 'dept_technique'},
            {'name': 'Urbanisme', 'xml_id': 'dept_urbanisme'},
            {'name': 'Social', 'xml_id': 'dept_social'},
            {'name': 'Culture', 'xml_id': 'dept_culture'},
            {'name': 'Environnement', 'xml_id': 'dept_environnement'},
            {'name': 'Voirie', 'xml_id': 'dept_voirie'},
            {'name': 'Travaux', 'xml_id': 'dept_travaux'},
            {'name': 'Eau et Assainissement', 'xml_id': 'dept_eau'},
            {'name': 'Marchés Publics', 'xml_id': 'dept_marches_publics'},
            {'name': 'Proximité', 'xml_id': 'dept_proximite'},
            {'name': 'Sécurité', 'xml_id': 'dept_securite'},
            {'name': 'Transport', 'xml_id': 'dept_transport'},
        ]

        Department = self.env['hr.department']
        created_count = 0

        for dept_data in departments_data:
            existing = Department.search([('name', '=', dept_data['name'])], limit=1)
            if not existing:
                Department.create({
                    'name': dept_data['name'],
                    'active': True,
                })
                created_count += 1

        return {
            'created': created_count,
            'message': f"{created_count} départements créés avec succès."
        }