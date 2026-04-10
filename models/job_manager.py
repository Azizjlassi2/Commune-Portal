# -*- coding: utf-8 -*-
from odoo import api, fields, models


class HrJob(models.Model):
    _inherit = 'hr.job'

    portal_role_key = fields.Char(string='Portal Role Key', index=True)


class PortalJobManager(models.AbstractModel):
    _name = 'portal.job.manager'
    _description = 'Gestionnaire des postes du portail'

    @api.model
    def init_jobs(self):
        jobs_data = [
            {'key': 'maire', 'name': 'Maire', 'department_ref': 'commune_portal.dept_direction'},
            {'key': 'adjoint_maire', 'name': 'Adjoint au Maire', 'department_ref': 'commune_portal.dept_direction'},
            {'key': 'secretaire_general', 'name': 'Secrétaire Général', 'department_ref': 'commune_portal.dept_administration'},
            {'key': 'chef_cabinet', 'name': 'Chef de Cabinet', 'department_ref': 'commune_portal.dept_direction'},
            {'key': 'chef_service_administratif', 'name': 'Chef de Service Administratif', 'department_ref': 'commune_portal.dept_administration'},
            {'key': 'agent_administratif', 'name': 'Agent Administratif', 'department_ref': 'commune_portal.dept_administration'},
            {'key': 'responsable_affaires_juridiques', 'name': 'Responsable Affaires Juridiques', 'department_ref': 'commune_portal.dept_juridique'},
            {'key': 'responsable_ressources_humaines', 'name': 'Responsable Ressources Humaines', 'department_ref': 'commune_portal.dept_rh'},
            {'key': 'chef_service_financier', 'name': 'Chef de Service Financier', 'department_ref': 'commune_portal.dept_finance'},
            {'key': 'comptable', 'name': 'Comptable', 'department_ref': 'commune_portal.dept_comptabilite'},
            {'key': 'tresorier', 'name': 'Trésorier', 'department_ref': 'commune_portal.dept_finance'},
            {'key': 'responsable_budget', 'name': 'Responsable Budget', 'department_ref': 'commune_portal.dept_budget'},
            {'key': 'chef_service_technique', 'name': 'Chef de Service Technique', 'department_ref': 'commune_portal.dept_technique'},
            {'key': 'ingenieur', 'name': 'Ingénieur', 'department_ref': 'commune_portal.dept_technique'},
            {'key': 'technicien_superieur', 'name': 'Technicien Supérieur', 'department_ref': 'commune_portal.dept_technique'},
            {'key': 'technicien', 'name': 'Technicien', 'department_ref': 'commune_portal.dept_technique'},
            {'key': 'agent_technique', 'name': 'Agent Technique', 'department_ref': 'commune_portal.dept_technique'},
            {'key': 'chef_service_urbanisme', 'name': 'Chef de Service Urbanisme', 'department_ref': 'commune_portal.dept_urbanisme'},
            {'key': 'architecte', 'name': 'Architecte', 'department_ref': 'commune_portal.dept_urbanisme'},
            {'key': 'urbaniste', 'name': 'Urbaniste', 'department_ref': 'commune_portal.dept_urbanisme'},
            {'key': 'responsable_amenagement', 'name': 'Responsable Aménagement du Territoire', 'department_ref': 'commune_portal.dept_urbanisme'},
            {'key': 'chef_service_social', 'name': 'Chef de Service Social', 'department_ref': 'commune_portal.dept_social'},
            {'key': 'assistant_social', 'name': 'Assistant Social', 'department_ref': 'commune_portal.dept_social'},
            {'key': 'chef_service_culturel', 'name': 'Chef de Service Culturel', 'department_ref': 'commune_portal.dept_culture'},
            {'key': 'animateur_culturel', 'name': 'Animateur Culturel', 'department_ref': 'commune_portal.dept_culture'},
            {'key': 'chef_service_environnement', 'name': 'Chef de Service Environnement', 'department_ref': 'commune_portal.dept_environnement'},
            {'key': 'responsable_proprete', 'name': 'Responsable Propreté', 'department_ref': 'commune_portal.dept_environnement'},
            {'key': 'agent_environnement', 'name': 'Agent Environnement', 'department_ref': 'commune_portal.dept_environnement'},
            {'key': 'chef_service_voirie', 'name': 'Chef de Service Voirie', 'department_ref': 'commune_portal.dept_voirie'},
            {'key': 'chef_service_travaux', 'name': 'Chef de Service Travaux', 'department_ref': 'commune_portal.dept_travaux'},
            {'key': 'conducteur_travaux', 'name': 'Conducteur de Travaux', 'department_ref': 'commune_portal.dept_travaux'},
            {'key': 'agent_voirie', 'name': 'Agent Voirie', 'department_ref': 'commune_portal.dept_voirie'},
            {'key': 'chef_service_eau', 'name': 'Chef de Service Eau et Assainissement', 'department_ref': 'commune_portal.dept_eau'},
            {'key': 'technicien_eau', 'name': 'Technicien Eau', 'department_ref': 'commune_portal.dept_eau'},
            {'key': 'agent_eau', 'name': 'Agent Eau', 'department_ref': 'commune_portal.dept_eau'},
            {'key': 'chef_service_marches', 'name': 'Chef de Service Marchés Publics', 'department_ref': 'commune_portal.dept_marches_publics'},
            {'key': 'responsable_approvisionnement', 'name': 'Responsable Approvisionnement', 'department_ref': 'commune_portal.dept_marches_publics'},
            {'key': 'responsable_secteur', 'name': 'Responsable de Secteur', 'department_ref': 'commune_portal.dept_proximite'},
            {'key': 'chef_quartier', 'name': 'Chef de Quartier', 'department_ref': 'commune_portal.dept_proximite'},
            {'key': 'delegue_municipal', 'name': 'Délégué Municipal', 'department_ref': 'commune_portal.dept_proximite'},
            {'key': 'chef_securite', 'name': 'Chef de Sécurité', 'department_ref': 'commune_portal.dept_securite'},
            {'key': 'gardien', 'name': 'Gardien', 'department_ref': 'commune_portal.dept_securite'},
            {'key': 'agent_securite', 'name': 'Agent de Sécurité', 'department_ref': 'commune_portal.dept_securite'},
            {'key': 'chef_service_transport', 'name': 'Chef de Service Transport', 'department_ref': 'commune_portal.dept_transport'},
            {'key': 'chauffeur', 'name': 'Chauffeur', 'department_ref': 'commune_portal.dept_transport'},
            {'key': 'membre_conseil', 'name': 'Membre du Conseil Municipal', 'department_ref': 'commune_portal.dept_direction'},
            {'key': 'autre', 'name': 'Autre (préciser)'},
        ]

        Job = self.env['hr.job']
        created_count = 0

        for job_data in jobs_data:
            existing = Job.search([('portal_role_key', '=', job_data['key'])], limit=1)
            if not existing:
                vals = {
                    'name': job_data['name'],
                    'portal_role_key': job_data['key'],
                    'active': True,
                }
                if job_data.get('department_ref'):
                    try:
                        vals['department_id'] = self.env.ref(job_data['department_ref']).id
                    except ValueError:
                        pass
                Job.create(vals)
                created_count += 1

        return {
            'created': created_count,
            'message': f"{created_count} postes créés avec succès."
        }
