# -*- coding: utf-8 -*-
{
    'name': 'Portail de la Commune',
    'version': '19.0.1.0.0',
    'category': 'Government',
    'summary': 'Portail citoyen et gouvernance locale numérique',
    'description': """
        Portail de la Commune - Odoo 19 Community
        ==========================================
        * Gestion des citoyens et usagers
        * E-Services et démarches administratives
        * Transparence budgétaire
        * Gouvernance locale participative
        * Web Services pour partenaires institutionnels
    """,
    'author': 'Commune de _______________',
    'website': 'https://www.commune.tn',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'web',
        'website',
        'portal',
        'mail',
        'auth_signup',
        'hr', 
    ],
    'data': [
        # Sécurité - DOIT ÊTRE CHARGÉ EN PREMIER
        "security/security_categories.xml",
        "security/security_privileges.xml",
        "security/security_groups.xml",
        # AMÉLIORATION #2: Record rules pour isolation par département
        'security/record_rules.xml',
        'security/ir.model.access.csv',
        
        
        # Données - Séquences avant les modèles qui les utilisent
        'data/departments_data.xml',
        'data/jobs_data.xml',
        'data/security_data.xml',
         'data/sequence.xml',
        
        # Vues
        'views/res_users_views.xml',
        'views/authorization_views.xml',
        'views/complaint_views.xml',
        'views/news_views.xml', 
        'views/budget_views.xml',   
        'views/menus.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}