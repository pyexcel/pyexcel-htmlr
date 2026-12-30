"""
pyexcel_htmlr.htmlr
~~~~~~~~~~~~~~~~~~~
html table reader using messytables

:copyright: (c) 2015-2020 by Onni Software Ltd & its contributors
:license: New BSD License
"""

import codecs
import xml.etree.ElementTree as etree

import html5lib
import pyexcel_io.service as service
from pyexcel_io.plugin_api import ISheet, IReader, NamedContent

# Nested tables are separate sheets. Only direct cells define this row.
ALL_TABLE_COLUMNS = "./td | ./th"


class HtmlTable(ISheet):
    def __init__(
        self,
        sheet,
        auto_detect_int=True,
        auto_detect_float=True,
        auto_detect_datetime=True,
    ):
        self._native_sheet = sheet
        self.__auto_detect_int = auto_detect_int
        self.__auto_detect_float = auto_detect_float
        self.__auto_detect_datetime = auto_detect_datetime
        self.__xml_table = self._native_sheet.payload
        self.__column_span = {}

    @property
    def name(self):
        return self._native_sheet.name

    def row_iterator(self):
        for element in self._native_sheet.payload.xpath(".//tr"):
            if self.__xml_table in element.xpath("./ancestor::table[1]"):
                yield element

    def column_iterator(self, row):
        # Age every active rowspan once per row, even when it occupies
        # the last columns and there is no following cell to visit them.
        occupied = self.__column_span
        self.__column_span = {
            column: left - 1
            for column, left in occupied.items()
            if left > 1
        }
        index = 0
        for element in row.xpath(ALL_TABLE_COLUMNS):
            while index in occupied:
                yield ""
                index += 1

            width = max(1, get_attribute("colspan", element))
            height = get_attribute("rowspan", element)
            for offset in range(width):
                if height > 1:
                    self.__column_span[index] = height - 1
                if offset == 0:
                    yield self.__convert_cell(text_from_element(element))
                else:
                    yield ""
                index += 1

        while index in occupied:
            yield ""
            index += 1

    def __convert_cell(self, cell_text):
        ret = None
        if self.__auto_detect_int:
            ret = service.detect_int_value(cell_text)
        if ret is None and self.__auto_detect_float:
            ret = service.detect_float_value(cell_text)
            shall_we_ignore_the_conversion = (
                ret in [float("inf"), float("-inf")]
            ) and self.__ignore_infinity
            if shall_we_ignore_the_conversion:
                ret = None
        if ret is None and self.__auto_detect_datetime:
            ret = service.detect_date_value(cell_text)
        if ret is None:
            ret = cell_text
        return ret


class HtmlPageInContent(IReader):
    def __init__(self, file_content, file_type, **keywords):
        self._keywords = keywords
        self.content_array = list(HtmlPageInContent.parse_html(file_content))

    def read_sheet(self, native_sheet_index):
        native_sheet = self.content_array[native_sheet_index]
        sheet = HtmlTable(native_sheet, **self._keywords)
        return sheet

    @staticmethod
    def parse_html(content):
        root = fromstring(content)
        for index, table in enumerate(root.xpath("//table"), 1):
            name = "Table %s" % index
            yield NamedContent(name, table)

    def close(self):
        pass


class HtmlPageInStream(HtmlPageInContent):
    def __init__(self, file_stream, file_type, **keywords):
        file_stream.seek(0)
        file_content = file_stream.read()
        super().__init__(file_content, file_type, **keywords)


class HtmlPageInFile(HtmlPageInContent):
    def __init__(self, file_name, file_type, **keywords):
        self.file_handle = codecs.open(file_name, "r")
        file_content = self.file_handle.read()
        super().__init__(file_content, file_type, **keywords)

    def close(self):
        if self.file_handle:
            self.file_handle.close()


def fromstring(s):
    tb = html5lib.getTreeBuilder("lxml", implementation=etree)
    p = html5lib.HTMLParser(tb, namespaceHTMLElements=False)
    return p.parse(s)


def text_from_element(elem):
    builder = []
    for x in elem.iter():
        if is_invisible_text(x):
            cell_str = x.tail or ""  # handle None values.
        else:
            cell_str = (x.text or "") + (x.tail or "")
        cell_str = cell_str.replace("\n", " ").strip()
        if x.tag == "br" or x.tag == "p":
            cell_str = "\n" + cell_str
        builder.append(cell_str)
    return "".join(builder).strip()


def is_invisible_text(elem):
    flag = False
    if elem.tag == "span":
        if "style" in elem.attrib:
            if "display:none" in elem.attrib["style"]:
                flag = True

    return flag


def get_attribute(tag, element):
    try:
        return int(element.attrib.get(tag, 1))
    except ValueError:
        return 1
