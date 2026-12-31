# coding: utf-8
from __future__ import unicode_literals, print_function
import csv
import json
from pprint import pformat
from mako.template import Template
from io import open
from datetime import datetime, date
from excel2xx.exporter import auto


def _defaultSerialize(obj):
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    raise TypeError("Type %s not serializable" % type(obj))


def toJson(excel, output, encoding="utf-8"):
    data = auto.export(excel)
    with open(output, "w", encoding=encoding) as fp:
        json.dump(data, fp, ensure_ascii=False, indent=4, default=_defaultSerialize)
    pass


def toMako(excel, output, template, encoding="utf-8"):
    data = auto.export(excel)
    with open(output, "w", encoding=encoding) as fp:
        context = {
            "excel": data, 
            "format": pformat,
        }
        with open(template, "r", encoding=encoding) as fpTmpl:
            text = Template(fpTmpl.read()).render(**context)
        fp.write(text)
    pass


def toMsgPack(excel, output, encoding="utf-8"):
    import msgpack

    data = auto.export(excel)
    with open(output, mode="wb") as fp:
        fp.write(msgpack.packb(data, default=_defaultSerialize))
    pass


def toCSV(excel, output, encoding="utf-8", sheet_name=None):
    sheets = [s for s in excel if sheet_name is None or s.name == sheet_name]
    if len(sheets) != 1:
        raise ValueError("CSV requires one sheet. Select a sheet by name with --sheet.")
    sheet = sheets[0]

    def cell(value):
        if isinstance(value, (dict, list, tuple)):
            return json.dumps(value, ensure_ascii=False, default=_defaultSerialize)
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        return value

    with open(output, "w", encoding=encoding, newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(sheet.fields()), lineterminator="\n")
        writer.writeheader()
        for row in sheet:
            writer.writerow({key: cell(value) for key, value in row.items()})
