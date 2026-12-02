# -*- coding: utf-8 -*-



from odoo import models, fields, api
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    is_attached=fields.Boolean(string="Attachment",
                            compute="_compute_is_attached",)


    @api.depends()
    def _compute_is_attached(self):
        """Computing the value of config_parameter to field of this model"""
        company = self.env.company
        if company.is_required:
            self.is_attached = True
        else:
            self.is_attached = False

    # def button(self):
    #     print()
    #     company=self.env.company
    #     if company.is_required:
    #         self.is_attached=True




    def button_confirm(self):
        """"Ensure that a purchase order cannot be confirmed unless at least
         one valid attachment is added."""
        if self.is_attached:
            attachment = (self.env['ir.attachment'].
                          search([('res_id', 'in', self.id)]))
            if not attachment:
                raise ValidationError("You can confirm a purchase order without"
                                      " an attachment")
            if not attachment.filtered(
                    lambda a: a.mimetype in ('application/pdf',
                                                 'image/jpeg', 'image/png')):
                raise ValidationError("Attached files should contain atleast "
                                      "one PDF or image")
        return super().button_confirm()






