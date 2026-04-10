# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class ResUsers(models.Model):
    _inherit = 'res.users'

    # Use the built-in res.users group field; do not redefine group_ids here.
    # Odoo 19 compliance: group_ids is the standard relational field for res.users

    portal_user_type = fields.Selection([
        ('citoyen', 'Citoyen'),
        ('association', 'Association'),
        ('partenaire', 'Partenaire Institutionnel'),
        ('agent', 'Agent Municipal'),
    ], string='Type d\'Utilisateur', default='citoyen')

    # Informations Citoyen
    citizen_cin = fields.Char(string='CIN', size=8)
    citizen_phone = fields.Char(string='Téléphone')
    citizen_address = fields.Text(string='Adresse')
    citizen_governorate = fields.Char(string='Gouvernorat')
    citizen_delegation = fields.Char(string='Délégation')

    # Informations Association
    association_matricule = fields.Char(string='Matricule Association')
    association_authorization_number = fields.Char(string="N° Autorisation")
    association_authorization_date = fields.Date(string='Date Autorisation')
    association_name = fields.Char(string='Nom Association')
    association_domain = fields.Char(string="Domaine d'Intérêt")
    association_president = fields.Char(string='Président')
    association_president_phone = fields.Char(string='Téléphone Président')
    association_interlocutor = fields.Char(string='Interlocuteur')
    association_interlocutor_function = fields.Char(string='Fonction Interlocuteur')
    association_members_count = fields.Integer(string='Nombre de Membres')  

    # Informations Partenaire
    partner_institution = fields.Char(string='Institution')

    partner_department = fields.Char(string='Département Institutionnel')
    # Informations Agent
    agent_employee_id = fields.Many2one('hr.employee', string='Employé')
    agent_department = fields.Many2one('hr.department', string='Département')
    agent_job_id = fields.Many2one(
        'hr.job',
        string='Rôle/Fonction',
        domain="[('portal_role_key', '!=', False)]",
    )

    # Mapping des postes aux groupes de sécurité
    # AMÉLIORATION #7: Utiliser groupes spécialisés au lieu de group_agent_general
    JOB_GROUP_MAPPING = {
        # === DIRECTION MUNICIPALE (Utilise group_admin_commune créé en #5) ===
        'maire': ['group_admin_commune'],
        'adjoint_maire': ['group_admin_commune'],
        'secretaire_general': ['group_admin_commune'],
        'chef_cabinet': ['group_admin_commune'],
        'delegue_municipal': ['group_admin_commune'],
        
        # === GROUPES OPÉRATIONNELS SPÉCIALISÉS (Au lieu de group_agent_general) ===
        # Administration & Support
        'chef_service_administratif': ['group_agent_admin'],
        'agent_administratif': ['group_agent_admin'],
        'responsable_affaires_juridiques': ['group_agent_admin'],
        'responsable_ressources_humaines': ['group_agent_admin'],
        'chef_service_marches': ['group_agent_admin'],
        'responsable_approvisionnement': ['group_agent_admin'],
        'chef_securite': ['group_agent_admin'],
        'gardien': ['group_agent_admin'],
        'agent_securite': ['group_agent_admin'],
        'chef_service_transport': ['group_agent_admin'],
        'chauffeur': ['group_agent_admin'],
        
        # Budget (Isolé - SEULEMENT gestion budget, pas operational)
        'chef_service_financier': ['group_agent_gestion_budget'],
        'comptable': ['group_agent_gestion_budget'],
        'tresorier': ['group_agent_gestion_budget'],
        'responsable_budget': ['group_agent_gestion_budget'],
        
        # Technique & Maintenance
        'chef_service_technique': ['group_agent_technique'],
        'ingenieur': ['group_agent_technique'],
        'technicien_superieur': ['group_agent_technique'],
        'technicien': ['group_agent_technique'],
        'agent_technique': ['group_agent_technique'],
        'chef_service_eau': ['group_agent_technique'],  # Eau = maintenance technique
        'technicien_eau': ['group_agent_technique'],
        'agent_eau': ['group_agent_technique'],
        
        # Urbanisme & Construction
        'chef_service_urbanisme': ['group_agent_urbanisme'],
        'architecte': ['group_agent_urbanisme'],
        'urbaniste': ['group_agent_urbanisme'],
        'responsable_amenagement': ['group_agent_urbanisme'],
        
        # Voirie & Infrastructure
        'chef_service_voirie': ['group_agent_voirie'],
        'chef_service_travaux': ['group_agent_voirie'],
        'conducteur_travaux': ['group_agent_voirie'],
        'agent_voirie': ['group_agent_voirie'],
        
        # Affaires Sociales
        'chef_service_social': ['group_agent_social'],
        'assistant_social': ['group_agent_social'],
        
        # Environnement & Propreté
        'chef_service_environnement': ['group_agent_environnement'],
        'responsable_proprete': ['group_agent_environnement'],
        'agent_environnement': ['group_agent_environnement'],
        
        # === RÔLES TRANSVERSAUX ===
        # Secteurs & e-Services (Admin avec e-Services)
        'responsable_secteur': ['group_agent_admin', 'group_agent_gestion_eservices'],
        'chef_quartier': ['group_agent_admin', 'group_agent_gestion_eservices'],
        
        # Contenu & Édition (Admin avec éditeur)
        'chef_service_culturel': ['group_agent_admin', 'group_agent_editeur'],
        'animateur_culturel': ['group_agent_editeur'],
        
        # === CONSEIL MUNICIPAL ===
        'membre_conseil': ['group_agent_conseil'],
        
        # === DÉFAUT ===
        'autre': ['group_agent_operational'],
    }

    # Mapping des postes aux départements (clés alignées avec la normalisation automatique)
    JOB_DEPARTMENT_MAPPING = {
        'maire': ['direction', 'administration'],
        'adjoint_maire': ['direction', 'administration'],
        'secretaire_general': ['administration'],
        'chef_cabinet': ['direction'],
        'chef_service_administratif': ['administration'],
        'agent_administratif': ['administration'],
        'responsable_affaires_juridiques': ['juridique', 'administration'],
        'responsable_ressources_humaines': ['ressources_humaines', 'administration'],
        'chef_service_financier': ['finance', 'comptabilite'],
        'comptable': ['comptabilite', 'finance'],
        'tresorier': ['finance', 'comptabilite'],
        'responsable_budget': ['finance', 'budget'],
        'chef_service_technique': ['technique'],
        'ingenieur': ['technique'],
        'technicien_superieur': ['technique'],
        'technicien': ['technique'],
        'agent_technique': ['technique'],
        'chef_service_urbanisme': ['urbanisme'],
        'architecte': ['urbanisme'],
        'urbaniste': ['urbanisme'],
        'responsable_amenagement': ['urbanisme'],
        'chef_service_social': ['social'],
        'assistant_social': ['social'],
        'chef_service_culturel': ['culture'],
        'animateur_culturel': ['culture'],
        'chef_service_environnement': ['environnement'],
        'responsable_proprete': ['environnement'],
        'agent_environnement': ['environnement'],
        'chef_service_voirie': ['voirie'],
        'chef_service_travaux': ['travaux'],
        'conducteur_travaux': ['travaux'],
        'agent_voirie': ['voirie'],
        'chef_service_eau': ['eau_et_assainissement'],
        'technicien_eau': ['eau_et_assainissement'],
        'agent_eau': ['eau_et_assainissement'],
        'chef_service_marches': ['marches_publics'],
        'responsable_approvisionnement': ['marches_publics'],
        'responsable_secteur': ['proximite'],
        'chef_quartier': ['proximite'],
        'delegue_municipal': ['proximite'],
        'chef_securite': ['securite'],
        'gardien': ['securite'],
        'agent_securite': ['securite'],
        'chef_service_transport': ['transport'],
        'chauffeur': ['transport'],
        'membre_conseil': ['direction', 'administration'],
        'autre': [],
    }

    # Champs de traçabilité
    created_by = fields.Many2one('res.users', string='Créé par', readonly=True)
    last_modified_by = fields.Many2one('res.users', string='Dernière modif. par', readonly=True)

    @api.model
    def create(self, vals):
        if isinstance(vals, list):
            prepared_vals = [self._prepare_create_vals(v) for v in vals]
            return super(ResUsers, self).create(prepared_vals)
        vals = self._prepare_create_vals(vals)
        return super(ResUsers, self).create(vals)

    def _prepare_create_vals(self, vals):
        if not isinstance(vals, dict):
            return vals

        # Validation des rôles selon le département
        if vals.get('agent_job_id') and vals.get('agent_department'):
            self._validate_job_department_compatibility(vals['agent_job_id'], vals['agent_department'])

        # Assignation automatique du groupe selon le type
        groups_to_add = []
        if vals.get('portal_user_type'):
            user_type = vals['portal_user_type']
            if user_type == 'citoyen':
                groups_to_add.append(self.env.ref('commune_portal.group_portail_citoyen').id)
            elif user_type == 'association':
                groups_to_add.append(self.env.ref('commune_portal.group_portail_association').id)
            elif user_type == 'partenaire':
                groups_to_add.append(self.env.ref('commune_portal.group_portail_partenaire').id)
            elif user_type == 'agent':
                groups_to_add.append(self.env.ref('commune_portal.group_agent_general').id)
                if vals.get('agent_job_id'):
                    for group_xml_id in self._get_groups_for_job(vals['agent_job_id']):
                        try:
                            group_id = self.env.ref(f'commune_portal.{group_xml_id}').id
                            if group_id not in groups_to_add:
                                groups_to_add.append(group_id)
                        except ValueError:
                            continue

        if groups_to_add:
            existing_groups = vals.get('group_ids', [])
            existing_ids = []
            if isinstance(existing_groups, list):
                for item in existing_groups:
                    if isinstance(item, (list, tuple)) and len(item) >= 2:
                        if item[0] == 4:
                            existing_ids.append(item[1])
                        elif item[0] == 6:
                            existing_ids.extend(item[2])
            groups_to_add.extend(existing_ids)
            # ✅ Commande Odoo 19 robuste : remplace complètement la liste
            vals['group_ids'] = [(6, 0, list(set(groups_to_add)))]

        vals['created_by'] = self.env.uid
        return vals

    def write(self, vals):
        # Validation des postes selon le département
        if vals.get('agent_job_id') or vals.get('agent_department'):
            job = vals.get('agent_job_id') or self.agent_job_id.id
            department = vals.get('agent_department') or self.agent_department.id
            if job and department:
                self._validate_job_department_compatibility(job, department)

        # ✅ Gestion sécurisée des groupes lors du changement de poste
        if vals.get('agent_job_id') and self.portal_user_type == 'agent':
            new_group_ids = self._get_groups_for_job(vals['agent_job_id'])
            if new_group_ids:
                current_ids = set(self.group_ids.ids)
                final_ids = list(current_ids.union(new_group_ids))
                
                if 'group_ids' not in vals:
                    vals['group_ids'] = [(6, 0, final_ids)]
                else:
                    # Fusionner avec les opérations existantes dans vals
                    ops = vals['group_ids']
                    extracted_ids = []
                    for op in ops:
                        if isinstance(op, (list, tuple)) and len(op) >= 2:
                            if op[0] == 4: extracted_ids.append(op[1])
                            elif op[0] == 6: extracted_ids.extend(op[2])
                    final_ids = list(set(final_ids + extracted_ids))
                    vals['group_ids'] = [(6, 0, final_ids)]

        # Traçabilité (Odoo 19 context compliance)
        if vals and not self.env.context.get('skip_tracking'):
            vals['last_modified_by'] = self.env.uid

        return super(ResUsers, self).write(vals)

    def _validate_job_department_compatibility(self, job_value, department_id):
        if not job_value or not department_id:
            return

        job = self._browse_job(job_value)
        if not job.exists():
            return

        job_key = self._get_job_key(job)
        if job_key == 'autre':
            return

        department = self.env['hr.department'].browse(department_id)
        if not department.exists():
            return

        # Normalisation étendue pour couvrir les cas réels (Ressources Humaines, Eau et Assainissement, etc.)
        department_name = (department.name.lower()
                           .replace(' ', '_')
                           .replace('é', 'e').replace('è', 'e').replace('ê', 'e')
                           .replace('à', 'a').replace('ç', 'c'))

        allowed_departments = self.JOB_DEPARTMENT_MAPPING.get(job_key, [])
        if allowed_departments and department_name not in allowed_departments:
            raise ValidationError(_(
                "Le poste '%s' n'est pas compatible avec le département '%s'. "
                "Départements autorisés: %s"
            ) % (
                job.name,
                department.name,
                ', '.join(allowed_departments)
            ))

    def _get_groups_for_job(self, job_value):
        job_key = self._get_job_key(job_value)
        if not job_key or job_key not in self.JOB_GROUP_MAPPING:
            return []

        group_ids = []
        for group_xml_id in self.JOB_GROUP_MAPPING[job_key]:
            try:
                group_id = self.env.ref(f'commune_portal.{group_xml_id}').id
                group_ids.append(group_id)
            except ValueError:
                continue
        return group_ids

    def _browse_job(self, job_value):
        Job = self.env['hr.job']
        if isinstance(job_value, int):
            return Job.browse(job_value)
        if isinstance(job_value, str) and job_value.isdigit():
            return Job.browse(int(job_value))
        if isinstance(job_value, (list, tuple)):
            if len(job_value) >= 2 and job_value[0] == 4:
                return Job.browse(job_value[1])
            if len(job_value) >= 3 and job_value[0] == 6 and isinstance(job_value[2], (list, tuple)) and job_value[2]:
                return Job.browse(job_value[2][0])
        return Job.browse([])

    def _get_job_key(self, job_value):
        job = job_value if hasattr(job_value, 'portal_role_key') else self._browse_job(job_value)
        if not job.exists():
            return None
        return job.portal_role_key or self._normalize_job_key(job.name)

    def _normalize_job_key(self, name):
        if not name:
            return ''
        return (name.lower().strip()
                .replace(' ', '_')
                .replace('é', 'e').replace('è', 'e').replace('ê', 'e')
                .replace('à', 'a').replace('ç', 'c'))

    @api.constrains('portal_user_type', 'agent_department', 'agent_job_id')
    def _check_agent_fields_required(self):
        for record in self:
            if record.portal_user_type == 'agent':
                if not record.agent_department:
                    raise ValidationError(_("Le département est obligatoire pour les agents municipaux."))
                if not record.agent_job_id:
                    raise ValidationError(_("Le rôle/fonction est obligatoire pour les agents municipaux."))