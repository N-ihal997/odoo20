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
    """Wizard model for transfer report"""
    _name = 'machine.transfer.report.wizard'
    _description = 'Machine Transfer Report Wizard'

    date_from=fields.Date(string="Date from")
    date_to=fields.Date(string="Date to")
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

    # def get_domain(self):
    #     """To retrieve the domain that helpful to use them in both pdf and xl report
    #     printing"""
    #     domain = []
    #     if self.date_from:
    #         domain.append(('date', '>=', self.date_from))
    #     if self.date_to:
    #         domain.append(('date', '<=', self.date_to))
    #     if self.customer_ids:
    #         domain.append(('customer_id', 'in', self.customer_ids.ids))
    #     if self.machine_ids:
    #         domain.append(('machine_id', 'in', self.machine_ids.ids))
    #     if self.transfer_type:
    #         domain.append(('transfer_type', '=', self.transfer_type))
    #     return domain
    #
    # def action_print_report(self):
    #     """Print a PDF report of transfers based on some filters"""
    #     if self.date_from > self.date_to:
    #         raise ValidationError("Date must be before date")
    #     transfers = self.env['machine.transfer'].search(self.get_domain())
    #     print(transfers)
    #     if not transfers:
    #         raise ValidationError("No transfers found")
    #     return self.env.ref(
    #         'machine.machine_transfer_report_action'
    #     ).report_action(transfers)

    def action_print_report(self):
        query="""
              SELECT id 
              FROM machine_transfer
              WHERE active=true
              """
        params=[]
        if self.date_from:
            query+="AND date >= %s "
            params.append(self.date_from)
        if self.date_to:
            query+="AND date <= %s "
            params.append(self.date_to)
        if self.customer_ids:
            query+="AND customer_id IN %s "
            params.append(tuple(self.customer_ids.ids))
        if self.machine_ids:
            query+="AND machine_id IN %s "
            params.append(tuple(self.machine_ids.ids))
        if self.transfer_type:
            query+="AND transfer_type = %s "
            params.append(self.transfer_type)
        query +="ORDER BY date,id"
        print("Query=",query)
        print("Params=",params)
        self.env.cr.execute(query,params)
        ids=[row[0] for row in self.env.cr.fetchall()]
        print("ids=",ids)
        if not ids:
            raise ValidationError("No transfers found")
        return self.env.ref(
            'machine.machine_transfer_report_action'
        ).report_action(ids)



    def action_print_blank_xlsx(self):
        """Print a xl report based on the filter in the wizard"""
        if self.date_from and not self.date_to:
            raise ValidationError("please complete the Date range")
        if self.date_from>self.date_to:
            raise ValidationError("Date must be before date")

        data = {
            'date_from': self.date_from,
            'date_to': self.date_to,
            'customer_ids': self.customer_ids.ids,
            'machine_ids': self.machine_ids.ids,
            'transfer_type': self.transfer_type,
        }
        print("Data in dictionary",data)
        print()
        return {
            'type' : 'ir.actions.report',
            'data':{'model':'machine.transfer.report.wizard',
                    'options':json.dumps(data, default=json_default),
                    'output_format': 'xlsx',
                    'report_name':'Transfer Report - %s'%(date.today()),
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
        if not transfers:
            raise ValidationError("No transfers found")

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output,{'in_memory': True})
        sheet = workbook.add_worksheet('Machine transfers')

        head={'bold':True, 'border':1, 'align':'center', 'font_color':'#000000'}
        head_green=workbook.add_format({**head, 'bg_color':'#28a745'})
        head_red=workbook.add_format({**head, 'bg_color':'#ff0000'})
        cell=workbook.add_format({'border':1,'bg_color':'#a2bcfa'})
        total=workbook.add_format({'border':1,'bold':True,'font_color':'#000000',
            'bg_color':'#c2a2fa'})
        sec_green=workbook.add_format({'bold':True,'font_color':'#28a745','font_size':13})
        sec_red=workbook.add_format({'bold':True,'font_color':'#ff0000','font_size':13})
        merge_format=workbook.add_format({'bold':True,'align':'center','font_size':14,
            'bg_color':'#86aab3'})
        info = workbook.add_format({'bold':True})

        row =0
        sheet.merge_range('B1:D1','All Transfers',merge_format)
        row+=4
        sections=[
            ('install','All installations',sec_green,head_green),
            ('remove','All removals',sec_red,head_red),
        ]
        for t_type,label,sec_fmt,head_fmt in sections:
            record=transfers.filtered(lambda t: t.transfer_type==t_type)
            if not record:
                continue
            sheet.write(row,1,label+':',sec_fmt)
            row+=1
            same_machines=len(set(record.mapped('machine_id')))==1
            same_serial=len(set(record.mapped('serial')))==1
            same_customer=len(set(record.mapped('customer_id')))==1
            show_customer=(t_type=='install')
            if same_machines:
                sheet.write(row,1,'Machine :'+(record[0].machine_id.name),info)
                row+=1
            if same_serial:
                sheet.write(row,1,'Serial :' + (record[0].serial),info)
                row+=1
            if show_customer and same_customer:
                sheet.write(row,1,'Customer :'+(record[0].customer_id.name),info)
                row += 1
            col=1
            show_table=(not same_machines or not same_serial or
                        (show_customer and not same_customer))
            if show_table:
                if not same_machines:
                    sheet.write(row,col,'Machine',head_fmt)
                    col+=1
                if not same_serial:
                    sheet.write(row,col,'Serial',head_fmt)
                    col+=1
                if show_customer and not same_customer:
                    sheet.write(row,col,'Customer',head_fmt)
                    col+=1
                row+=1
                for rec in record:
                    col=1
                    if not same_machines:
                        sheet.write(row,col,rec.machine_id.name,cell)
                        col+=1
                    if not same_serial:
                        sheet.write(row, col, rec.serial, cell)
                        col += 1
                    if show_customer and not same_customer:
                        sheet.write(row,col,rec.customer_id.name,cell)
                        col += 1
                    row+=1
            sheet.write(row,1,f'Total :{len(record)}',total)
            row+=3
        sheet.autofit()
        workbook.close()
        output.seek(0)
        response.stream.write(output.read())
        output.close()