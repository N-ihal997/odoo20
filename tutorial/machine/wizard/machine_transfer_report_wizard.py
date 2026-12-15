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

    def get_domain(self):
        """To retrieve the domain that helpful to use them in both pdf and xl report
        printing"""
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
        return domain

    def action_print_report(self):
        """Print a PDF report of transfers based on some filters"""
        if self.date_from > self.date_to:
            raise ValidationError("Date must be before date")
        transfers = self.env['machine.transfer'].search(self.get_domain())
        print(transfers)
        if not transfers:
            raise ValidationError("No transfers found")
        return self.env.ref(
            'machine.machine_transfer_report_action'
        ).report_action(transfers)

    def action_print_blank_xlsx(self):
        """Print a xl report based on the filter in the wizard"""
        if self.date_from>self.date_to:
            raise ValidationError("Date must be before date")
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
        """Helps to generate xl report"""
        domain=[]
        if data.get('date_from'):
            domain.append(('date', '>=', data['date_from']))
        if data.get('date_to'):
            domain.append(('date', '<=', data['date_to']))
        if data.get('customer_ids'):
            domain.append(('customer_id', 'in', data['customer_ids']))
        if data.get('machine_ids'):
            domain.append(('machine_id', 'in', data['machine_ids']))
        if data.get('transfer_type'):
            domain.append(('transfer_type', '=', data['transfer_type']))
        transfers = self.env['machine.transfer'].search(domain)

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output,{'in_memory': True})
        sheet = workbook.add_worksheet('Machine transfers')

        title=workbook.add_format({'bold':True , 'align':'center', 'font_size':12})
        head={'bold':True, 'border':1, 'align':'center', 'font_color':'#000000'}
        head_green=workbook.add_format({**head, 'bg_color':'#28a745'})
        head_red=workbook.add_format({**head, 'bg_color':'#ff0000'})
        cell_green=workbook.add_format({'border':1,'bg_color':'#bafaa2'})
        cell_red=workbook.add_format({'border':1,'bg_color':'#eda091'})

        total=workbook.add_format({'border':1,'bold':True,'font_color':'#000000'})
        sec_green=workbook.add_format({'bold':True,'font_color':'#28a745','font_size':13})
        sec_red=workbook.add_format({'bold':True,'font_color':'#ff0000','font_size':13})
        show_customer=True
        merge_format=workbook.add_format({'bold':True,'align':'center','font_size':14,
            'bg_color':'#86aab3'})
        row =0
        sheet.set_column('B:B',20)
        sheet.set_column('D:D', 30)
        sheet.merge_range('B1:D1','All Transfers',merge_format)
        row+=4
        sections=[
            ('install','All installations',sec_green,head_green,show_customer),
            ('remove','All removals',sec_red,head_red,not show_customer),
        ]
        for t_type,label,sec_fmt,head_fmt,show_customer in sections:
            record=transfers.filtered(lambda t: t.transfer_type==t_type)
            if not record:
                continue
            sheet.write(row,1,label+':',sec_fmt)
            row+=1
            headers=['Machine','Serial no']
            if show_customer:
                headers.append('Customer')
            for col,name in enumerate(headers):
                sheet.write(row,col+1,name,head_fmt)
            row+=1
            for rec in record:
                if rec.transfer_type=='install':
                    sheet.write(row,1,rec.machine_id.name or '',cell_green)
                    sheet.write(row,2,rec.serial or '',cell_green)
                    if show_customer:
                        sheet.write(row,3,rec.customer_id.name or '',cell_green)
                    row+=1


                elif rec.transfer_type=='remove':
                    sheet.write(row, 1, rec.machine_id.name or '', cell_red)
                    sheet.write(row, 2, rec.serial or '', cell_red)
                    if show_customer:
                        sheet.write(row, 3, rec.customer_id.name or '', cell_red)
                    row += 1


            sheet.write(row,1,f'Total : {len(record)}',total)
            row+=3

        workbook.close()
        output.seek(0)
        response.stream.write(output.read())
        output.close()