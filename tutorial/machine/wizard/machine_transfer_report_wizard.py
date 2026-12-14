# -*- coding: utf-8 -*-

import io
import json
import base64


from datetime import datetime,date
from dateutil.rrule import rrule, DAILY
from odoo import api,fields,models
from odoo.exceptions import ValidationError
from odoo.tools import date_utils,json_default

try:
    from odoo.tools.misc import xlsxwriter
except ImportError:
    import xlsxwriter


class MachineTransferReportWizard(models.TransientModel):
    _name = 'machine.transfer.report.wizard'
    _description = 'Machine Transfer Report Wizard'


    date_from=fields.Date(String="Date from")
    date_to=fields.Date(String="Date to")
    customer_ids=fields.Many2many('res.partner',
                                  'customer_report_relation',
                                  'customer_id',
                                  'report_id',
                                  string='Customers')
    machine_ids=fields.Many2many('machine.management',
                                 'machine_report_relation',
                                 'machine_id',
                                 'report_id',
                                 string='Machines')
    transfer_type=fields.Selection(selection=[('install','Install'),
                                              ('remove','Remove')],
                                              string='Transfer Type')



    def action_print_report(self):
        """Print a report of transfers based on some filters"""
        if self.date_from > self.date_to:
            raise ValidationError("Date must be before date")
        domain = []
        if self.date_from:
            domain.append(('date', '>=', self.date_from))
        if self.date_to:
            domain.append(('date', '<=', self.date_to))
        if self.customer_ids:
            domain.append(('customer_id', 'in', self.customer_ids.ids))
        if self.machine_ids:
            domain.append(('machine_id', 'in', self.machine_ids.ids))
        if self.transfer_type:
            domain.append(('transfer_type', '=', self.transfer_type))
        print(domain)
        transfers = self.env['machine.transfer'].search(domain)
        print(transfers)
        if not transfers:
            raise ValidationError("No transfers found")
        return self.env.ref(
            'machine.machine_transfer_report_action'
        ).report_action(transfers)


    def action_print_blank_xlsx(self):
        if self.date_from>self.date_to:
            raise ValidationError("Date must be before date")
        domain = []
        if self.date_from:
            domain.append(('date', '>=', self.date_from))
        if self.date_to:
            domain.append(('date', '<=', self.date_to))
        if self.customer_ids:
            domain.append(('customer_id', 'in', self.customer_ids.ids))
        if self.machine_ids:
            domain.append(('machine_id', 'in', self.machine_ids.ids))
        if self.transfer_type:
            domain.append(('transfer_type', '=', self.transfer_type))
        print(domain)
        transfers = self.env['machine.transfer'].search(domain)
        print(transfers)
        data = {
            'date_from': self.date_from,
            'date_to': self.date_to,
            'customer_ids': self.customer_ids.ids,
            'machine_ids': self.machine_ids.ids,
            'transfer_type': self.transfer_type,
        }
        return {
            'type' : 'ir.actions.report',
            'data':{'model':'machine.transfer.report.wizard',
                    'options':json.dumps(data, default=json_default),
                    'output_format': 'xlsx',
                    'report_name':'Transfer Report',
                    },
            'report_type': 'xlsx',
        }

    def get_xlsx_report(self, data, response):
        print("Getting xlsx report")



