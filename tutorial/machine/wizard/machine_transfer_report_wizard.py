# -*- coding: utf-8 -*-


from odoo import api,fields,models
from odoo.exceptions import ValidationError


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
        data={
            'transfer_type':self.transfer_type,
        }
        print(data)
        print(domain)
        transfers = self.env['machine.transfer'].search(domain)
        if not transfers:
            raise ValidationError("No transfers found")
        print(transfers)
        return self.env.ref(
            'machine.machine_transfer_report_action'
        ).report_action(transfers)


