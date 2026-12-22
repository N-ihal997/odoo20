# -*- coding: utf-8 -*-
from PIL.ImageChops import offset

from odoo import http,Command
from odoo.http import request
from markupsafe import Markup
from odoo.release import description
from odoo import fields




class ServicePortalController(http.Controller):
    def _get_customer_machines(self):
        partner=request.env.user.partner_id
        asset= request.env['machine.management'].sudo().search([
            ('customer_id','=', partner.id),
            ('state','=','in service')
        ])
        return asset

    def _render_form(self,error=None):
        return request.render('machine.service_form_template',{
            'default':fields.Date.today(),
            'machines':self._get_customer_machines(),
            'customer':request.env.user.partner_id,
        })

    @http.route('/website/service/form',type='http',auth='user',website=True)
    def service_form(self,**kw):
        return self._render_form()

    @http.route('/website/service/create', type='http', auth='user',methods=['POST'],
        website=True,csrf=True)
    def service_create(self,**post):
        partner = request.env.user.partner_id

        machines=self._get_customer_machines()
        machine_id = int(post.get('machine_id') or 0)
        machine=machines.filtered(lambda m: m.id == machine_id)
        print("machine in filtered",machine)
        service_date = post.get('date')

        description=(post.get('description') or '').strip()
        print("MACHINE = ",machine)


        existing_service = request.env['machine.service'].sudo().search([
            ('machine_id','=', machine.id),
            ('customer_id', '=', partner.id),
            ('state', 'in', ['request','started'])
        ])
        print(existing_service)
        if not existing_service:
            service=request.env['machine.service'].sudo().create({
                'machine_id':machine.id,
                'customer_id':machine.customer_id.id,
                'company_id':machine.company_id.id,
                'description':description,
                'date':service_date,
                'state':'request',
                'service_parts_ids':[Command.create({
                    'product_id':part.product_id.id,
                    'quantity':part.quantity,
                    'unit':part.unit,
                })for part in machine.component_ids]
            })

            requestor=request.env.user.partner_id
            body=Markup(
                "<b>%s</b> requested a service for <b>%s</b>"
            )%(requestor.name,machine.name)

            if description:
                body+=Markup("<br/>Description: %s")%description


            service.message_post(
                body=body,
                message_type='comment',
                subtype_xmlid='mail.mt_note',
                author_id=requestor.id,
            )
            return request.redirect('/website/service/success/')
        else:
            return request.render(
                'machine.service_form_template', {
                    'default': fields.Date.today(),
                    'machines': self._get_customer_machines(),
                    'customer': partner,
                    'error': (
                        "%s is already associated with a service."
                    )%machine.name,
                }
            )

    @http.route('/website/service/success/', type='http', auth='user', website=True)
    def service_success(self):
        return request.render('machine.service_created_template',)



