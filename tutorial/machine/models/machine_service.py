# -*- coding: utf-8 -*-
from odoo import models,fields,api
from odoo import Command
from odoo.exceptions import ValidationError,UserError,AccessError


class MachineService(models.Model):
    """Class deals with machine service and their details......."""
    _name = 'machine.service'
    _description = 'Machine Service'
    _rec_name = 'machine_id'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    machine_id=fields.Many2one("machine.management",
                               string="Machine",
                               required=True,
                               tracking=True)
    customer_id = fields.Many2one("res.partner",
                                  string="Customer",
                                  required=True,
                                  tracking=True)
    date = fields.Date(string="Date",
                           required=True,
                       default=fields.Date.today())
    description = fields.Text(string="Description")
    internal_notes=fields.Html(string="Internal Notes")
    tech_person_ids=fields.Many2many("res.users",
                                string="Technician",
                                tracking=True,
                                 required=True)
    state=fields.Selection([('request','Requested'),
                            ('open','Open'),
                            ('started','Started'),
                            ('done','Done'),
                            ('cancel','Cancelled'),],
                           default='open',
                           string="State",
                           tracking=True)
    company_id=fields.Many2one("res.company",
                               string="Company",
                               tracking=True)

    service_parts_ids=fields.One2many('machine.parts',
                              'service_parts_id')

    #/////////////////////////////////////////////////////////////////////////
    invoice_id=fields.Many2one('account.move',
                               string='Invoice',
                               readonly=True,
                               )
    invoice_count=fields.Integer("invoice count",
                                 compute="compute_invoice_count")
    # ///////////////////////////////////////////////////////////////////////
    is_paid = fields.Boolean(string='Is paid?',
                             compute='check_if_paid',
                                    default=False)
    is_sent = fields.Boolean(string='Is sent?',
                             compute='check_if_sent',
                             default=False)

    active=fields.Boolean(default=True)



    # service_allowed_machine_ids=fields.Many2many("machine.management",
    #                                              compute="service_allowed_machines")

    # @api.depends('machine_id.state')
    # def service_allowed_machines(self):
    #     machines=self.env['machine.management'].search([('state', '=', 'in service')])
    #     for record in self:
    #         record.write({
    #             'service_allowed_machine_ids':[
    #                 Command.link(id)
    #                 for id in machines.ids
    #             ]
    #         })



    @api.onchange('machine_id')
    def components_at_service(self):
        """Parts consumed for the machine during service"""
        self.write({
            'service_parts_ids':[
                Command.clear()
            ]
        })
        self.write({
            'customer_id':[
                Command.clear()
            ]
        })
        parts = []
        for record in self.machine_id.component_ids:
            # print(self.machine_id.component_ids)
            parts.append(Command.create({
                        'product_id':record.product_id.id,
                        'quantity':record.quantity,
                        'unit':record.unit.id
                    }))
        self.service_parts_ids = parts
        if self.machine_id.customer_id:
            self.write({
                'customer_id':self.machine_id.customer_id
            })





    def accept_a_request(self):
        """To accept a request"""
        for record in self:
            if record.state=='request':
                record.state = 'open'

    def start_a_service(self):
        """Define button function  to start a service case"""
        for record in self:
            if record.state=='open':
                record.state='started'

    def close_a_service(self):
        """Define button function to close a service case"""
        template = self.env.ref("machine.mail_template_service_case_closed")
        for record in self:
            if record.state=='started':
                record.state='done'
                # record.machine_id.crone_creating_new_service()
                email_values = {'email_from': self.env.user.email}
                template.send_mail(self.id, force_send=True,
                                   email_values=email_values)



    # //////////////////////////////////////////////////////////////////////
    def service_payment(self):
        """Creating invoice for the service with a default service charge"""
        invoice_line=[]
        service=self.env.ref('machine.service_charge',
                             raise_if_not_found=False)
        if not service:
            raise UserError("Service charge product not exist in your database")
        for record in self:
            invoice_line.append({
                'product_id':service.id,
                'quantity': 1,
                'price_unit': 150
            })
        for part in self.service_parts_ids:
            invoice_line.append({
                'product_id':part.product_id.id,
                'quantity':part.quantity,
                'price_unit':part.product_id.list_price
            })
        # print(invoice_line)
        invoice=self.customer_id.invoice_ids.filtered(
            lambda m: m.move_type=='out_invoice' and m.state=='draft'
        )[:1]
        if invoice:
            invoice.write({
                'invoice_line_ids':[Command.create(vals) for vals in
                                    invoice_line]
            })
        else:
            invoice = self.env['account.move'].create({
                'move_type': 'out_invoice',
                'partner_id': self.customer_id.id,
                'invoice_line_ids': [Command.create(vals) for vals in
                                     invoice_line],
            })
        self.write({
            'invoice_id':invoice
        })
        return{
            'type': 'ir.actions.act_window',
            'name': 'Invoice',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'view_mode':'form',
            'target':'current'
        }


#     /////////////
    @api.depends('invoice_id')
    def compute_invoice_count(self):
        """Compute the no.of invoices of the service"""
        for record in self:
            record.invoice_count=len(record.invoice_id)

    def view_service_invoice(self):
        """To view  invoice of the current service"""
        # print(self.id)
        # print(self.invoice_id)
        self.ensure_one()
        return{
            'type': 'ir.actions.act_window',
            'name': 'Invoice',
            'res_model': 'account.move',
            'res_id':self.invoice_id.id,
            'view_mode': 'form',
            'target':'current'
        }

    def cancel_a_service(self):
        """Action for the cancel button"""
        for record in self:
            record.state='cancel'



    @api.depends('invoice_id.payment_state')
    def check_if_paid(self):
        """Checking whether invoice paid or not"""
        for record in self:
            record.is_paid = record.invoice_id.payment_state == 'paid'

    @api.depends('invoice_id.status_in_payment')
    def check_if_sent(self):
        """Check whether the invoice sent or not"""
        for record in self:
            record.is_sent=record.invoice_id.status_in_payment == 'sent'


    def action_archive(self):
        if not self.env.user.has_group('machine.group_manager'):
            raise AccessError("Only manager can archive or delete service cases")
        super().action_archive()



