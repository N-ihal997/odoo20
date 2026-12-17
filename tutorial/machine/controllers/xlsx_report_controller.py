# -*- coding: utf-8 -*-


import json
from fileinput import filename

from odoo import http
from odoo.http import request
from odoo.http.stream import content_disposition
from odoo.http.dispatcher import serialize_exception
from odoo.tools import html_escape


class XLSXReportController(http.Controller):
    """Xlsx Report controller"""
    @http.route('/xlsx_reports', type='http', auth='user', methods=['POST'],
                csrf=False)
    def get_report_xlsx(self, model, options, output_format, report_name):
        """xlsx report"""
        report_obj = request.env[model].with_user(request.session.uid)
        print("Controller",report_obj)
        options = json.loads(options)
        print("Controller",options)
        token = 'dummy-because-api-expects-one'
        print("Controller",token)
        try:
            if output_format == 'xlsx':
                print("Controller",output_format)
                response = request.make_response(
                    None,
                    headers=[
                        ('Content-Type', 'application/vnd.ms-excel'),
                        ('Content-Disposition', content_disposition(report_name + '.xlsx'))
                    ]
                )
                print("Controller",response)
                report_obj.get_xlsx_report(options, response)
            response.set_cookie('fileToken', token)
            return response
        except Exception as e:
            se = serialize_exception(e)
            error = {
                'code': 200,
                'message': 'Odoo Server Error',
                'data': se
            }
            return request.make_response(html_escape(json.dumps(error)))

