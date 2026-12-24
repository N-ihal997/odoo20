# -*- coding: utf-8 -*-
from odoo import http

from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.http import request

class MachineCustomerPortal(CustomerPortal):

    def _prepare_service_domain(self,partner):
        return [
            ('customer_id', '=',partner.id),
            ('state', 'in', ['request','open','started','done'])
        ]

    @http.route('/my/services',type='http',auth='user',website=True)
    def portal_my_services(self, **kw):
        partner = request.env.user.partner_id
        domain = self._prepare_service_domain(partner)
        services = request.env['machine.service'].sudo().search(
            domain,
            order='date desc'
        )
        values = {
            'services': services,
            'page_name':'service'
        }
        return request.render(
            'machine_website.portal_my_services',
            values
        )