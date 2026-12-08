# -*- coding: utf-8 -*-

from odoo import models,api,fields
from ast import literal_eval

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    state = fields.Selection([
        ('draft', 'Draft'),
        ('waiting', 'Waiting Another Operation'),
        ('confirmed', 'Waiting'),

        ('assigned', 'Ready'),
        ('to approve', 'Approve'),
        ('done', 'Done'),
        ('cancel', 'Cancelled'),
    ], string='Status', compute='_compute_state',
        copy=False, index=True, readonly=True, store=True, tracking=True,
        help=" * Draft: The transfer is not confirmed yet. Reservation doesn't apply.\n"
             " * Waiting another operation: This transfer is waiting for another operation before being ready.\n"
             " * Waiting: The transfer is waiting for the availability of some products.\n(a) The shipping policy is \"As soon as possible\": no product could be reserved.\n(b) The shipping policy is \"When all products are ready\": not all the products could be reserved.\n"
             " * Ready: The transfer is ready to be processed.\n(a) The shipping policy is \"As soon as possible\": at least one product has been reserved.\n(b) The shipping policy is \"When all products are ready\": all product have been reserved.\n"
             " * Done: The transfer has been processed.\n"
             " * Cancelled: The transfer has been cancelled.")
    is_user=fields.Boolean(string='IS USER',
                           default=False,
                        compute="_compute_is_user",)


    @api.depends()
    def _compute_is_user(self):
        param = self.env['ir.config_parameter'].sudo().get_str(
            'stock_settings.user_ids')
        users = self.env['res.users'].browse(literal_eval(param))
        print(users)
        user = self.env.user
        print(int(user))
        if int(user) in users.ids:
            self.is_user=True
        else:
            self.is_user=False



    def button_validate(self):
        print(self.move_ids)

        validation=self.move_ids.mapped('product_id.is_partial_delivery')
        print(validation)
        if not all(validation):
            print("One product is false")
            self.state='to approve'
        else:
            super().button_validate()




    def button_approve(self):
        self.state='done'

