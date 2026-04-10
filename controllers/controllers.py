# from odoo import http


# class CommunePortal(http.Controller):
#     @http.route('/commune_portal/commune_portal', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/commune_portal/commune_portal/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('commune_portal.listing', {
#             'root': '/commune_portal/commune_portal',
#             'objects': http.request.env['commune_portal.commune_portal'].search([]),
#         })

#     @http.route('/commune_portal/commune_portal/objects/<model("commune_portal.commune_portal"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('commune_portal.object', {
#             'object': obj
#         })

