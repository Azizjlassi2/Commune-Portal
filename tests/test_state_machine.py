# -*- coding: utf-8 -*-
"""
Tests pour le mécanisme de gestion des états
"""
from odoo.tests import common
from odoo.exceptions import ValidationError


class TestCommuneComplaintStateMachine(common.TransactionCase):
    """Test les transitions d'état de CommuneComplaint"""
    
    def setUp(self):
        super().setUp()
        self.user = self.env.ref('base.user_demo')
        self.agent = self.env.ref('base.user_admin')
        self.complaint = self.env['commune.complaint'].create({
            'user_id': self.user.id,
            'subject': 'Test Plainte',
            'description': 'Description test',
            'category': 'voirie',
        })
    
    def test_complaint_initial_state(self):
        """Test que la plainte est créée en état Soumis"""
        self.assertEqual(self.complaint.state, 'submitted')
        self.assertIsNotNone(self.complaint.submitted_date)
    
    def test_complaint_receive_transition(self):
        """Test la transition Soumis → Reçu"""
        self.complaint.action_receive()
        self.assertEqual(self.complaint.state, 'received')
        self.assertIsNotNone(self.complaint.received_date)
        self.assertEqual(self.complaint.state_changed_by.id, self.env.uid)
    
    def test_complaint_start_requires_assignment(self):
        """Test que action_start() require une assignation"""
        self.complaint.action_receive()
        
        # Doit échouer sans assignation
        with self.assertRaises(ValidationError):
            self.complaint.action_start()
        
        # Succès après assignation
        self.complaint.assigned_to = self.agent
        self.complaint.action_start()
        self.assertEqual(self.complaint.state, 'in_progress')
    
    def test_complaint_resolve_requires_response(self):
        """Test que action_resolve() require une réponse"""
        self.complaint.write({
            'assigned_to': self.agent.id,
            'state': 'in_progress'
        })
        
        # Doit échouer sans réponse
        with self.assertRaises(ValidationError):
            self.complaint.action_resolve()
        
        # Succès après réponse
        self.complaint.response = 'Plainte traitée'
        self.complaint.action_resolve()
        self.assertEqual(self.complaint.state, 'resolved')
        self.assertIsNotNone(self.complaint.resolution_date)
    
    def test_complaint_invalid_transition(self):
        """Test que les transitions invalides sont bloquées"""
        # Essayer de passer directement de Soumis à Résolu
        with self.assertRaises(ValidationError):
            self.complaint.write({'state': 'in_progress'})
            self.complaint.action_resolve()
    
    def test_complaint_reject_from_any_state(self):
        """Test le rejet depuis différents états"""
        self.complaint.response = 'Motif de rejet'
        self.complaint.action_reject()
        self.assertEqual(self.complaint.state, 'rejected')
        
        # Test rejet depuis "reçu"
        complaint2 = self.env['commune.complaint'].create({
            'user_id': self.user.id,
            'subject': 'Test 2',
            'description': 'Description',
            'category': 'autre',
        })
        complaint2.action_receive()
        complaint2.response = 'Motif de rejet'
        complaint2.action_reject()
        self.assertEqual(complaint2.state, 'rejected')
    
    def test_complaint_state_logging(self):
        """Test que les changements d'état sont enregistrés"""
        self.complaint.action_receive()
        
        # Vérifier que le message est enregistré dans Chatter
        messages = self.complaint.message_ids
        self.assertTrue(any('reçue' in msg.body for msg in messages))


class TestCommuneAuthorizationStateMachine(common.TransactionCase):
    """Test les transitions d'état de CommuneAuthorization"""
    
    def setUp(self):
        super().setUp()
        self.user = self.env.ref('base.user_demo')
        self.commission_member = self.env.ref('base.user_admin')
        self.authorization = self.env['commune.authorization'].create({
            'user_id': self.user.id,
            'authorization_type': 'batir',
            'property_address': 'Rue Test, 123',
        })
    
    def test_authorization_initial_state(self):
        """Test que l'autorisation est créée en état Soumis"""
        self.assertEqual(self.authorization.state, 'submitted')
        self.assertIsNotNone(self.authorization.submitted_date)
    
    def test_authorization_receive_transition(self):
        """Test la transition Soumis → Reçu"""
        self.authorization.action_receive()
        self.assertEqual(self.authorization.state, 'received')
        self.assertIsNotNone(self.authorization.received_date)
    
    def test_authorization_send_to_commission(self):
        """Test l'envoi en commission"""
        self.authorization.action_receive()
        self.authorization.action_send_to_commission()
        self.assertEqual(self.authorization.state, 'commission_review')
        self.assertIsNotNone(self.authorization.reviewed_date)
    
    def test_authorization_approve_requires_response(self):
        """Test que l'approbation require une réponse"""
        self.authorization.write({'state': 'commission_review'})
        
        # Doit échouer sans réponse
        with self.assertRaises(ValidationError):
            self.authorization.action_approve()
        
        # Succès après réponse
        self.authorization.response = 'Approvée suite à examen'
        self.authorization.action_approve()
        self.assertEqual(self.authorization.state, 'approved')
        self.assertIsNotNone(self.authorization.approved_date)
    
    def test_authorization_reject_requires_reason(self):
        """Test que le rejet require un motif"""
        self.authorization.action_receive()
        
        # Doit échouer sans motif
        with self.assertRaises(ValidationError):
            self.authorization.action_reject()
        
        # Succès après motif
        self.authorization.response = 'Non conforme au PLU'
        self.authorization.action_reject()
        self.assertEqual(self.authorization.state, 'rejected')
    
    def test_authorization_invalid_transition(self):
        """Test que les transitions invalides sont bloquées"""
        # De Soumis, on ne peut pas aller directement à Approuvé
        with self.assertRaises(ValidationError):
            self.authorization.write({'state': 'approved'})
    
    def test_authorization_state_workflow(self):
        """Test le workflow complet"""
        # Soumis → Reçu
        self.authorization.action_receive()
        self.assertEqual(self.authorization.state, 'received')
        
        # Reçu → Commission
        self.authorization.action_send_to_commission()
        self.assertEqual(self.authorization.state, 'commission_review')
        
        # Commission → Approuvé
        self.authorization.response = 'Approuvée'
        self.authorization.action_approve()
        self.assertEqual(self.authorization.state, 'approved')
        
        # Aucune transition possible depuis Approuvé
        with self.assertRaises(ValidationError):
            self.authorization.action_reject()


class TestStateMachineEdgeCases(common.TransactionCase):
    """Test les cas limites du système"""
    
    def test_concurrent_state_changes(self):
        """Test les changements d'état concurrents"""
        complaint = self.env['commune.complaint'].create({
            'user_id': self.env.ref('base.user_demo').id,
            'subject': 'Test',
            'description': 'Desc',
            'category': 'autre',
        })
        
        # Deux changements rapides
        complaint.action_receive()
        complaint.assigned_to = self.env.ref('base.user_admin')
        complaint.action_start()
        
        self.assertEqual(complaint.state, 'in_progress')
    
    def test_state_history_tracking(self):
        """Test que l'historique des changements est correct"""
        complaint = self.env['commune.complaint'].create({
            'user_id': self.env.ref('base.user_demo').id,
            'subject': 'Test',
            'description': 'Desc',
            'category': 'autre',
        })
        
        initial_changer = complaint.state_changed_by
        initial_date = complaint.state_changed_date
        
        complaint.action_receive()
        
        # Vérifier que l'historique est mis à jour
        self.assertIsNotNone(complaint.state_changed_by)
        self.assertIsNotNone(complaint.state_changed_date)
        self.assertGreater(complaint.state_changed_date, initial_date)
