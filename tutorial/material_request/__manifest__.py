# -*- coding: utf-8 -*-
{
    'name':'Material request',
    'version':'20.0.1.0.0',
    'depends':['base','hr','sale','purchase'],
     'author':'Doe',
    'application':True,
    'license':'LGPL-3',
    'data':[
        'security/ir.access.csv',
        'security/material_request_groups.xml',
        'data/ir_sequence_data.xml',
        'views/employee_request_views.xml',
        'views/employee_menu.xml'
    ]

}