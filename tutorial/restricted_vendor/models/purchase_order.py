# -*- coding: utf-8 -*-

from odoo import models,api,fields
from odoo.exceptions import ValidationError

class PurchaseOrder(models.Model):
    _inherit='purchase.order'

    is_restricted = fields.Boolean(string="Restricted",
                                   related="partner_id.is_restricted")
    restricted_count = fields.Integer(string="Restricted Count",
                                      related="partner_id.restricted_count")
    restricted_quantity = fields.Integer(string="Restricted Quantity",
                                         related="partner_id."
                                                 "restricted_quantity")

    @api.constrains('order_line','order_line.product_qty','order_line.product_id')
    def restricting_the_partner(self):
            """Restrict the vendor based on the quantity and order line count."""
            length_of_order_line = len(self.order_line)
            quantity = sum(self.order_line.mapped('product_qty'))
            if (self.is_restricted and
                    length_of_order_line > self.restricted_count):
                if (self.is_restricted and
                        quantity > self.restricted_quantity):
                    raise ValidationError("It exceeds the order line limit "
                                          " and quantity limit the vendor.")
                else:
                    raise ValidationError("It exceeds the order line limit"
                                          " of the vendor")
            elif (self.is_restricted and
                  quantity > self.restricted_quantity):
                if (self.is_restricted and
                        length_of_order_line > self.restricted_count):
                    raise ValidationError("It exceeds the order line limit "
                                          "and quantity limit of the vendor.")
                else:
                    raise ValidationError("It exceeds the Quantity limit "
                                          " of the vendor")
            errors = []
            for record in self.order_line.mapped('product_id'):
                partners = record.seller_ids.mapped('partner_id')
                if len(partners) == 0:
                    continue
                restriction = (partners.mapped('is_restricted'))
                if any(restriction) != True:
                    count_of_vendors = len(partners)
                    errors.append(
                        f"{record.name} had  {count_of_vendors} vendors \n"
                    )
            if errors:
                error_list = "".join(errors)
                raise ValidationError(
                    f"These product have not restricted vendors:\n{error_list}")

