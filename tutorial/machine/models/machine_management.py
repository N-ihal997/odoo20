# -*- coding: utf-8 -*-
from openpyxl.cell import read_only

from odoo import models, fields, api
from odoo.exceptions import ValidationError,UserError,AccessError
from datetime import date
from odoo import Command
from dateutil.relativedelta import relativedelta

class MachineManagement(models.Model):
    _name = 'machine.management'
    _description='machines'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    name=fields.Char(string='Name',
                     tracking=True,
                     help="Name of the machine",
                     required=True)

    date_of_purchase=fields.Date(string='Date of purchase',
                                 tracking=True,
                                 help="Date of purchase",
                                 default=fields.Date.today())
    currency_id = fields.Many2one('res.currency',
                                  string="Currency",
                                  required=True,
                                  default=lambda
                                      self: self.env.user.company_id
                                  .currency_id.id)
    purchase_value=fields.Monetary(string='Purchase Value',
                                   tracking=True,
                                   help="The value which machine purchased",
                                   required=True)
    customer_id=fields.Many2one('res.partner',
                                string='Customer',
                                tracking=True,
                                readonly=True,
                                help="Customer associated with this machine")
    state=fields.Selection([("active","Active"),
                            ("in service","In Service")],
                           default='active',
                           string='State',
                           tracking=True,
                           help="State of the machine")
    image=fields.Image(help="Add image if you want")
    description=fields.Text(string='Description',
                            tracking=True,
                            help="Description of the machine")
    Is_warranty=fields.Boolean(string='Warranty',
                              help="Warranty of the machine",
                              tracking=True)
    machine_instructions=fields.Html(string='Machine Instructions')
    serial_no=fields.Char(string='Serial No',
                          required=True,
                          copy=False)
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        index=True
    )

    reference_number = fields.Char(string="Reference Number",
                                   default='New', readonly=True,
                                   copy=False)

    machine_type_id=fields.Many2one('machine.type',string="Type")


    #////////////Transfer smart button
    transfer_ids=fields.One2many('machine.transfer',
                                 'machine_id',
                                 string='Transfers')
    transfer_count=fields.Integer(string='Transfer Count',
                                  compute='count_transfers')
    # //////////
    tag_ids=fields.Many2many('machine.tags',
                             relation='machine_management_machine_tags_rel',
                             column1='machine_management_id',
                             column2='machine_tags_id',
                             string="Tag")

    speciality_ids=fields.Many2many('machine.tags',
                                  relation='machine_management_specialty_rel',
                                  column1='machine_management_id',
                                  column2='machine_speciality_id',
                                  string='Specialities')

    component_ids=fields.One2many('machine.parts',
                              'component_id')
    machine_age=fields.Integer(string="Machine age",
                               compute="compute_age_of_machine")
    active=fields.Boolean(default=True)

    # /////////// service smart button
    service_ids=fields.One2many('machine.service',
                                'machine_id')
    service_count=fields.Integer(string='Service Count',
                                 compute="count_services")

    # TASK5--------------------------------------------------------------------------------------------
    service_frequency=fields.Selection([('monthly','Monthly'),
                                        ('weekly','Weekly'),
                                        ('yearly','Yearly')],
                                       String='Service frequency',
                                       tracking=True)
    last_serviced_date=fields.Date(string='Last serviced',
                              tracking=True,
                              compute='compute_last_service_date')

    _check_types = models.Constraint(
        'unique(serial_no)',
        'The serial no should be unique',
    )

    # def COMPANIES(self):
    #     user_mine=self.env.user
    #     print(user_mine)
    # --------------------------------------------------------------------------
    # def add_component(self):
    #     for record in self:
    #         machine = self.env['machine.management'].browse(self.id)
    #         print(machine)
    #         machine.write({
    #             'order_ids':[
    #                 Command.create({
    #                     'product_id': 6,
    #                     'quantity': 2,
    #                 })
    #             ]
    #         })
    #
    # def update_component(self):
    #     for record in self:
    #         machine = self.env['machine.management'].browse(self.id)
    #         machine.write({
    #             'order_ids': [
    #                 Command.update(3,{
    #                     'quantity': 10,
    #                 })
    #             ]
    #         })
    #
    # def clear(self):
    #     for record in self:
    #         machine=self.env['machine.management'].browse(self.id)
    #         machine.write({
    #             'order_ids':[
    #                 Command.delete(3)
    #             ]
    #         })
    #
    #
    # def link(self):
    #     for record in self:
    #         machine = self.env['machine.management'].browse(self.id)
    #         machine.write({
    #             'order_ids':[
    #                 Command.link(4)
    #             ]
    #         })
    #
    # def unlink(self):
    #     for record in self:
    #         machine= self.env['machine.management'].browse(self.id)
    #         machine.write({
    #             'order_ids':[
    #                 Command.unlink(18)
    #             ]
    #         })
    #
    # def settt(self):
    #     for record in self:
    #         machine= self.env['machine.management'].browse(self.id)
    #         machine.write({
    #             'order_ids':[
    #                 Command.set([5,4])
    #             ]
    #         })
    # --------------------------------------------------------------------------

    @api.constrains('purchase_value')
    def purchase_value_constraint(self):
        """Warn if the purchase value is negative"""
        for record in self:
            if record.purchase_value<0:
                raise ValidationError(
                    "The purchase value should be greater than 0")

#     Seqence number
    @api.model_create_multi
    def create(self, vals):
        """To creates a unique sequence no for all machines"""
        for val in vals:
            if val.get('reference_number',('New'))==('New'):
                val['reference_number']=(self.env['ir.sequence']
                                         .next_by_code('machine.management'))
        return super(MachineManagement,self).create(vals)

    def action_new_transfer(self):
        """To redirect to a new transfer for the current machine"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'New Transfer',
            'res_model': 'machine.transfer',
            'view_mode':'form',
            'target':'current',
            'context':{
                'default_machine_id':self.id,
            }

        }

    def action_new_service(self):
        """To redirect to a new service for the current machine"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'New Transfer',
            'res_model': 'machine.service',
            'view_mode':'form',
            'target':'current',
            'context':{
                'default_machine_id':self.id,
            }

        }


    # ///////////
    @api.depends('transfer_ids')
    def count_transfers(self):
        """To count the transfers in which machine included"""
        for record in self:
            record.transfer_count=len(record.transfer_ids)

    def action_view_transfer(self):
        """To view the transfers of the current machine"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'view Transfer',
            'res_model': 'machine.transfer',
            'view_mode':'list,form',
            'domain':[
                ('machine_id','=',self.id),
            ],
            'target':'current',
        }
#     //////////////
#     /////////////
    @api.depends('service_ids')
    def count_services(self):
        """To count the no.of services associated with specific machine"""
        for record in self:
            record.service_count=len(record.service_ids)

    def  action_view_service(self):
        """To view the services associated with specific machine"""
        self.ensure_one()
        return{
            'type': 'ir.actions.act_window',
            'name': 'view Service',
            'res_model': 'machine.service',
            'view_mode': 'list,form',
            'domain':[
                ('machine_id','=',self.id)
            ],
            'target':'current',
        }
 #     /////////////////


    @api.depends('date_of_purchase')
    def compute_age_of_machine(self):
        """Function to calculate the age of the machine"""
        for record in self:
            years=relativedelta(date.today(),record.date_of_purchase).years
            record.machine_age=years

    #
    # @api.ondelete(at_uninstall=False)
    # def deleting_machines(self):
    #     """Warn if tries to delete a machine with any transfer"""
    #     for record in self:
    #         if record.transfer_count>0:
    #             raise UserError("You can't delete the machines that already"
    #                             " associated with a transfer")

    def unlink(self):
        """Warn if tries to delete a machine with any transfer"""
        for record in self:
            if record.transfer_count > 0:
                raise UserError("You can't delete the machine that already"
                                " associated with a transfer")
        return super().unlink()


    @api.depends('service_ids.date','service_ids.state')
    def compute_last_service_date(self):
        """Compute and retrieve the last serviced datre of the machine"""
        for record in self:
            service=self.env['machine.service'].search(
                [('machine_id','=',record.id),
                 ('state','=','done')],
                order='date desc',
                limit=1
            )
            record.last_serviced_date=service.date

    def action_archive(self):
        """Archive the machines that are active and closes the service cases
         if any exists in open or started."""
        if not self.env.user.has_group('machine.group_manager'):
            raise AccessError("Only manager can archive or delete machines")
        for record in self:
            if record.state == 'in service':
                raise UserError(
                    "You can't archive a machine that in service state")
            else:
                opened = record.env['machine.service'].search(
                    [('machine_id', '=', record.id),
                     '|', ('state', '=', 'open'), ('state', '=', 'started')]
                )
                if opened:
                    opened.write({
                        'state': 'cancel'
                    })
                    record.transfer_ids.action_archive()
                    super().action_archive()
                    return {
                        'type': 'ir.actions.client',
                        'tag': 'display_notification',
                        'params': {
                            'type': 'warning',

                            'message': 'Opened cases where closed',
                            'sticky': False,
                            'next': {
                                'type': 'ir.actions.act_window_close'
                            },
                        },
                    }
                else:
                    record.transfer_ids.action_archive()
                    super().action_archive()



    def action_unarchive(self):
        """Unarchive the machines with respect to the transfers associated with
         it"""
        self.with_context(active_test=False).transfer_ids.action_unarchive()
        return super().action_unarchive()

    @api.model
    def crone_creating_new_service(self):
        """Creating a new recurring service for the machines.It also checks
        whether a service already existed there for machine if exist it skip
        that machine record else it will create a new service for machines that
        already beign in service state."""
        print(self)
        intervals = {
            'weekly':relativedelta(weeks=1),
            'monthly':relativedelta(months=1),
            'yearly':relativedelta(years=1),
        }
        service=self.env['machine.service']
        machines=self.search([
            ('state','=','in service'),
            ('service_frequency','!=',False),
            ('customer_id','!=',False),
        ])
        due_machines=machines.filtered(
            lambda m: (m.last_serviced_date +
                       intervals[m.service_frequency])==date.today()
        )
        for record in due_machines:
            if record.service_ids.filtered(
                lambda m:  m.state in ('open','started')
            ):
                continue
            base = record.last_serviced_date
            last_done=record.service_ids.filtered(
                lambda s: s.state =='done').sorted('date')[-1:]
            technicians=last_done.tech_person_ids
            service.create({
                'machine_id':record.id,
                'customer_id':record.customer_id.id,
                'company_id':record.company_id.id,
                'date':base + intervals[record.service_frequency],
                'tech_person_ids':[Command.set(technicians.ids)],
                'service_parts_ids':[Command.create({
                    'product_id': parts.product_id.id,
                    'quantity': parts.quantity,
                    'unit': parts.unit.id
                })for parts in record.component_ids],
            })











