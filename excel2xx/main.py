# encoding: utf-8
"""Export data from Excel file.

Usage:
    excel2xx.py json    <excel> -o FILE [options]
    excel2xx.py csv     <excel> -o FILE [--sheet=NAME] [options]
    excel2xx.py msgpack <excel> -o FILE [options]
    excel2xx.py mako    <excel> --template=FILE [options]
    excel2xx.py build   --from=DIR --to=DIR  [options]
    excel2xx.py codegen --from=DIR --to=GLOB [options]
    excel2xx.py --version

Arguments:
    <excel>                        Excel file path.

Options:
    -h --help                      show this help infomation and exit.
    --version                      show version and exit.
    -o --output=FILE               output to file.
    --sheet=NAME                   Sheet to export as CSV.
    --name-row=NAME_ROW            name row number. [default: 1]
    --type-row=TYPE_ROW            type row number. [default: 2]
    --desc-row=DESC_ROW            desc row number. [default: 3]
    --data-row=DATA_ROW            data row number. [default: 4]
    -v --verbose                   show debug infomation.
    -vv --verbose2                 show more debug infomation.
"""

import os
import traceback
from docopt import docopt
from excel2xx import Excel, export, FieldMeta
from excel2xx.version import VERSION


def main(args):
    if args["--version"]:
        print(VERSION)
        return 0
    src = args["<excel>"]
    dest = args["--output"]

    if src:
        src = os.path.realpath(src)
    if dest:
        dest = os.path.realpath(dest)

    if not os.path.isfile(src):
        print("Unexist file:" + src)
        return 1

    meta = FieldMeta(
        name=int(args["--name-row"]) - 1,
        type=int(args["--type-row"]) - 1,
        desc=int(args["--desc-row"]) - 1,
        data=int(args["--data-row"]) - 1,
    )
    excel = Excel(src, fieldMeta=meta)
    if args["json"]:
        dest = dest or make_fname(src, ".json")
        export.toJson(excel, dest)
    elif args["csv"]:
        export.toCSV(excel, dest, sheet_name=args["--sheet"])
    elif args["msgpack"]:
        dest = dest or make_fname(src, ".msgp")
        export.toMsgPack(excel, dest)
    elif args["mako"]:
        template = args["--template"]
        if not template:
            print("Missing '--template', which is mako template file.")
            return 1
        dest = dest or os.path.splitext(template)[0]
        export.toMako(excel, dest, template)
    elif args["build"]:
        raise NotImplementedError("build is developing.")
    elif args["codegen"]:
        raise NotImplementedError("codegen is developing.")
    else:
        print("Invalid subcmd.")
        return 2
    return 0


def main_docopt(argv=None):
    args = docopt(__doc__, argv)
    if args["--verbose2"]:
        print(args)
    try:
        return main(args)
    except Exception as e:
        errorMsg = traceback.format_exc() if args["--verbose"] else e
        print(errorMsg)
        return 2
    pass

def make_fname(src, ext):
    return os.path.splitext(src)[0] + ext

if __name__ == "__main__":
    import sys

    exit(main_docopt(sys.argv))
