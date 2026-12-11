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
        ('to approve', 'To review'),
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
        user = self.env.user
        if int(user) in users.ids:
            self.is_user=True
        else:
            self.is_user=False



    def button_validate(self):
        print(self.env.context)
        if self.env.context.get('default_show_transfers') == False:
            return super().button_validate()
        else:
            for picking in self:
                print("Picking", picking)
                partial_moves = picking.move_ids.filtered(
                    lambda m: m.product_uom_qty != m.quantity
                )
                print("Partial", partial_moves)

                for move in partial_moves:
                    print("move", move)
                    if not move.product_id.is_partial_delivery:
                        print('product', move.product_id.name)
                        self.state = 'to approve'
                        return
            return super().button_validate()

    def button_approve(self):
        return super().button_validate()


