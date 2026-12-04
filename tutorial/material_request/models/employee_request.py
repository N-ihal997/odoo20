# -*- coding: utf-8 -*-


from odoo import fields,api,models
from datetime import date
from odoo import Command

class EmployeeRequest(models.Model):
    _name = 'employee.request'
    _description = "Employee Request"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'employee_id'


    employee_id=fields.Many2one('hr.employee',
                         string="Created By",
                         tracking=True,
                         required=True)

    material_ids=fields.One2many('employee.materials',
                                 'material_id')

    reference_number = fields.Char(string="Reference Number",
                                   default='New', readonly=True,
                                   copy=False)
    date_of_request=fields.Date(string="Date",
                                default=fields.Date.today(),
                                tracking=True)
    state=fields.Selection([('new','New'),
                            ('submit','Submitted'),
                            ('approved','Approved'),
                            ('rejected','Rejected'),
                            ('cancel','Cancelled'),],
                           default="new")

    company_id=fields.Many2one('res.company',
                               string='Company',
                               default=lambda self: self.env.user.company_id)
    purchase_order_count=fields.Integer(string="Po count",readonly=True)




    @api.model_create_multi
    def create(self, vals):
        """To creates a unique sequence no for all machines"""
        for val in vals:
            if val.get('reference_number', ('New')) == ('New'):
                val['reference_number'] = (self.env['ir.sequence']
                                           .next_by_code('employee.request'))
        return super(EmployeeRequest, self).create(vals)


    def submit(self):
        self._create_rfqs()
        self._create_internal_transfer()
        self.state='submit'

    def approve(self):
        self.state='approved'

    def reject(self):
        self.state='rejected'

    def cancel(self):
        self.state='cancel'



    def _create_rfqs(self):
        po_lines=self.material_ids.filtered(lambda l:
                                            l.medium_of_retrieval=='po')
        print(po_lines)
        print()
        vendors=self.material_ids.mapped('seller_ids')
        purchase_orders=self.env['purchase.order']
        print(vendors)
        print()
        for vendor in vendors:
            print(vendor.name,"+",vendor.id)
            vendor_lines=po_lines.filtered(lambda l: vendor in l.seller_ids)
            print("Vendors",vendor_lines)
            po=self.env['purchase.order'].create({
                'partner_id':vendor.id,
                'date_order':date.today(),
                'order_line':[Command.create({
                    'product_id':p.product_id.id,
                    'name':p.product_id.name,
                    'product_qty':p.quantity,
                    'price_unit':p.product_id.list_price
                })for p in vendor_lines]
            })
            purchase_orders+=po
        self.purchase_order_count=len(purchase_orders)

    def view_purchase_orders(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Purchase orders',
            'res_model': 'purchase.order',
            'view_mode': 'list,form',
            'target': 'current'

        }




    def _create_internal_transfer(self):
        print("hello")

