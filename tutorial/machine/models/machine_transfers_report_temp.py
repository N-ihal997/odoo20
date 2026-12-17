# -*- coding: utf-8 -*-
from odoo import api,fields,models
from odoo.exceptions import ValidationError

class MachineTransfersReportTemp(models.AbstractModel):
    _name = 'report.machine.machine_transfer_report'


    @api.model
    def _get_report_values(self,docids,data=None):
        """Function retrieve values from report model"""

        wizard=(self.env['machine.transfer.report.wizard'].browse(docids))

        query = """ \
                SELECT id \
                FROM machine_transfer \
                WHERE active = true \
              """
        params = []
        if wizard.date_from:
            query += "AND date >= %s "
            params.append(wizard.date_from)
        if wizard.date_to:
            query+="AND date <= %s "
            params.append(wizard.date_to)
        if wizard.customer_ids:
            query+="AND customer_id IN %s "
            params.append(tuple(wizard.customer_ids.ids))
        if wizard.machine_ids:
            query+="AND machine_id IN %s "
            params.append(tuple(wizard.machine_ids.ids))
        if wizard.transfer_type:
            query+="AND transfer_type = %s "
            params.append(wizard.transfer_type)
        query+="ORDER BY id"
        self.env.cr.execute(query, params)
        ids = [row[0] for row in self.env.cr.fetchall()]
        if not ids:
            raise ValidationError("No transfers found")
        return {
            'docs': self.env['machine.transfer'].browse(ids)
        }
