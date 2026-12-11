# -*- coding: utf-8 -*-


from odoo import fields,api,models
from datetime import date
from odoo import Command
from odoo.exceptions import UserError,ValidationError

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
    purchase_order_ids=fields.One2many('purchase.order',
                                       'request_id')

    purchase_order_count=fields.Integer(string="Po count",readonly=True)
    internal_transfer_ids=fields.One2many('stock.picking',
                                          'request_id')
    internal_transfer_count=fields.Integer(string="Transfer count",
                                           readonly=True)

    account_line_ids=fields.One2many('account.move.line',
                                     'request_line_id',
                                     readonly=True)




    @api.model_create_multi
    def create(self, vals):
        """To creates a unique sequence no for all machines"""
        for val in vals:
            if val.get('reference_number', ('New')) == ('New'):
                val['reference_number'] = (self.env['ir.sequence']
                                           .next_by_code('employee.request'))
        return super(EmployeeRequest, self).create(vals)


    def submit(self):
        """To submit a request"""
        self._create_rfqs()
        self._create_internal_transfer()
        self.state='submit'

    def approve(self):
        """To approve a request"""
        self.state='approved'

    def reject(self):
        """To reject a request"""
        self.state='rejected'

    def cancel(self):
        """TO cancel a request"""
        self.state='cancel'



    def _create_rfqs(self):
        """To create rfq in request"""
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
                'request_id': self.id,
                'order_line':[Command.create({
                    'product_id':p.product_id.id,
                    'name':p.product_id.name,
                    'product_qty':p.quantity,
                    'price_unit':p.product_id.list_price
                })for p in vendor_lines]
            })
            po.button_confirm()
            purchase_orders+=po
        self.purchase_order_count=len(purchase_orders)

    def view_purchase_orders(self):
        """To view the purchase orders"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Purchase orders',
            'res_model': 'purchase.order',
            'view_mode': 'list,form',
            'target': 'current',
            'domain': [
                ('request_id', '=', self.id)
            ]

        }




    def _create_internal_transfer(self):
        """creating internal transfers for the request"""
        int_lines=self.material_ids.filtered(lambda l:
                                            l.medium_of_retrieval=='INT')
        print(int_lines)
        operation_type = self.env.ref('stock.picking_type_internal',
                               raise_if_not_found=False)
        if not operation_type:
            raise UserError(
                "This operation type not exists.")
        internal_transfers=self.env['stock.picking']
        for line in int_lines:
            print(line.source_location_id,line.destination_location_id)
            int=self.env['stock.picking'].create({
                'partner_id':self.employee_id.work_contact_id.id,
                'picking_type_id': operation_type.id,
                'request_id':self.id,
                'location_id': line.source_location_id.id,
                'location_dest_id': line.destination_location_id.id,
                'move_ids':[Command.create({
                    'product_id': line.product_id.id,
                    'product_uom_qty': line.quantity
                })]
            })
            int.button_validate()
            internal_transfers+=int
        self.internal_transfer_count=len(internal_transfers)

    def view_internal_transfers(self):
        """To view the internal transfers """
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'transfers',
            'res_model': 'stock.picking',
            'view_mode': 'list,form',
            'domain': [
                ('request_id', '=', self.id)
            ],
            'target': 'current',
        }

    @api.constrains('material_ids','material_ids.quantity')
    def purchase_quantity_constraint(self):
        """To check if a order line had quantity zero"""
        if any(i==0 for i in self.material_ids.mapped('quantity')):
            raise ValidationError("Quantity shouldn't be zero")



    def pay(self):
        """To create bill for all puchase and make them paid and then make the
        bill lines visible if the bill is paid"""
        purchase_orders = self.purchase_order_ids
        purchase_orders.action_create_invoice()
        bills = purchase_orders.mapped('invoice_ids').filtered(
            lambda b: b.state == 'draft')
        for bill in bills:
            if not bill.invoice_date:
                bill.invoice_date = date.today()
            for bill_line in bill.invoice_line_ids:
                bill_line.request_line_id=self.id
                if bill_line.purchase_line_id:
                    bill_line.quantity = bill_line.purchase_line_id.product_qty
            bill.action_post()



