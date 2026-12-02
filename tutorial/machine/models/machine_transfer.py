# -*- coding: utf-8 -*-
from pickle import FALSE
"""Model deals with machine transfers"""
from odoo import models,fields,api
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta
from datetime import date
from odoo import Command


class MachineTransfer(models.Model):
    """Includes fields for machines and its work flows"""
    _name = 'machine.transfer'
    _description = 'Machine Transfer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'machine_id'



    machine_id = fields.Many2one('machine.management',
                                 string='Machine',
                                 required=True)
    # serial= fields.Char(string='Serial Number',compute='_auto_serial')
    serial=fields.Char(string='Serial',
                       related='machine_id.serial_no')
    date = fields.Date(string='Date of transfer',
                       default=fields.Date.today())
    date_of_remove=fields.Date(string='Date of remove')
    transfer_type = fields.Selection([('install','Install'),
                                      ('remove','Remove')],
                                     string='Transfer Type',
                                     default='install')
    customer_id = fields.Many2one('res.partner',
                                  string='Customer',
                                  tracking=True)
    internal_notes = fields.Html(string='Internal Notes',)
    is_transferred=fields.Boolean(string='Is Transferred?',
                                  default=False)
    is_removed=fields.Boolean(string='Is Removed?',
                              default=False)
    no_of_days=fields.Integer(string='No of Days',
                              compute='_compute_number_of_days')
    # /////////
    alternate_ids=fields.Many2many('machine.management',
                                  compute='compute_alternate_ids')
    active = fields.Boolean(default=True)

    company_id=fields.Many2one("res.company",
        String="Company",
        related='machine_id.company_id'
    )

    @api.depends('transfer_type')
    def compute_alternate_ids(self):
        """To retrieve the machine based on the transfer type"""
        all_machines=self.env['machine.management'].search([])
        active_machines= (all_machines.search([('state', '=', 'active')]))
        in_service_machines=(all_machines.
                             search([('state', '=', 'in service')]))
        for record in self:
            if record.transfer_type == 'install':
                # active=len(active_machines.ids)
                # for i in range(active):
                record.write({
                    'alternate_ids':[
                        Command.link(id)
                        for id in active_machines.ids
                    ]
                })
            elif record.transfer_type == 'remove':
                record.write({
                    'alternate_ids':[
                        Command.link(id)
                        for id in in_service_machines.ids
                    ]
                })
            else:
                record.write({
                    'alternate_ids':[
                        Command.link(id)
                        for id in all_machines.ids
                    ]
                })






    def transfer_machine(self):
        """To transfer a machine"""
        for record in self:
            if record.transfer_type == 'install':
                record.machine_id.write({
                    'customer_id':record.customer_id,
                    'state':'in service'
                })
                record.write({
                    'is_transferred':True
                })
            else:
                record.machine_id.write({
                    'customer_id':False,
                    'state':'active'
                })
                record.write({
                    'is_removed':True
                })


    @api.depends('date','date_of_remove')
    def _compute_number_of_days(self):
        """To compute how much days the machine was in service"""
        for record in self:
            if record.date_of_remove:
                delta=record.date_of_remove-record.date
                record.no_of_days=delta.days
                if record.date_of_remove == date.today():
                    record.no_of_days = 1
            else:
                record.no_of_days=0

    @api.ondelete(at_uninstall=False)
    def delete_transfer(self):
        for record in self:
            if (record.transfer_type == 'install' or
                    record.transfer_type == 'remove'):
                raise UserError("The transfer related with machines cannot be"
                                " removed")
