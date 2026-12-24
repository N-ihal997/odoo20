# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
class WebsiteMachine(http.Controller):
   @http.route('/get_machines', auth="public", type='jsonrpc',
               website=True)
   def get_machines(self):
       """Get the website categories for the snippet."""
       machines = request.env[
           'machine.management'].sudo().search_read(
           [],
           fields=[
               'name',
               'date_of_purchase',
               'purchase_value',
               'state',
               'image',
           ],
           order='date_of_purchase desc'
       )
       return{
           'machines': machines,
       }

